"""Loopback-only, read-only inspection. Scientific readers load lazily."""
import argparse
from contextlib import closing
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import sqlite3
import sys
from urllib.parse import parse_qsl, urlsplit

ASSETS = Path(__file__).parent
TABS = ("definitions", "incoming", "outgoing", "evidence", "grounds", "deferred", "quarantined")


@dataclass(frozen=True)
class Limits:
    nodes: int = 15
    edges: int = 14
    hops: int = 2
    page: int = 12

    def __post_init__(self):
        if not (2 <= self.nodes <= 64 and 1 <= self.edges <= 96
                and 1 <= self.hops <= 4 and 1 <= self.page <= 40):
            raise ValueError("limits outside inspector bounds")


class Catalog:
    """Return plain, ordered pages. Cursor keys are exclusive within a query."""

    def __init__(self, path, limits=Limits()):
        self.url = path.resolve().as_uri() + "?mode=ro&immutable=1"
        self.limits = limits

    def query(self, params):
        cap = self.limits
        with closing(sqlite3.connect(self.url, uri=True, cached_statements=0)) as db:
            db.execute("pragma cache_size=-2048")
            # Stop unexpected broad scans rather than certify partial coverage.
            steps = iter(range(1000))
            db.set_progress_handler(lambda: next(steps, None) is None, 1000)
            if params.get("op") == "sources":
                return dict(sources=[json.loads(r[0]) for r in db.execute(
                    "SELECT info FROM release ORDER BY name LIMIT 16")], limits=vars(cap))
            src = params["src"]
            key = params.get("id", "")
            after = params.get("after", "")
            op = params["op"]
            if not db.execute("SELECT 1 FROM release WHERE name=?", (src,)).fetchone():
                raise ValueError("unknown view")
            if op == "search":
                prefix = params.get("q", "").casefold()
                if prefix.startswith("http"):
                    prefix = prefix.rsplit("/", 1)[-1]
                if ":" in prefix and not prefix.startswith("_:"):
                    prefix = prefix.replace(":", "_", 1)
                term, previous = json.loads(after) if after else (prefix, "")
                if not isinstance(term, str) or not term.startswith(prefix) or not isinstance(previous, str):
                    raise ValueError("bad cursor")
                rows = db.execute("""SELECT term,id FROM lookup
                    WHERE src=? AND (term,id)>(?,?) ORDER BY term,id LIMIT ?""",
                                  (src, term, previous, cap.page+1)).fetchall()
                hits = [r for r in rows if r[0].startswith(prefix)]
                return dict(items=[self.node(db, src, i) for t, i in hits[:cap.page]],
                            next=json.dumps(hits[cap.page-1]) if len(hits)>cap.page else "")
            if op == "review":
                row = db.execute("SELECT info FROM review WHERE id=?", (key,)).fetchone()
                return dict(review=json.loads(row[0]) if row else None)
            if op == "detail":
                tab = params["tab"]
                if tab not in TABS:
                    raise ValueError("unknown panel")
                rows = db.execute("""SELECT key,body FROM detail WHERE src=? AND root=?
                    AND tab=? AND key>? ORDER BY key LIMIT ?""",
                                  (src, key, tab, after, cap.page+1)).fetchall()
                return dict(items=[json.loads(r[1]) for r in rows[:cap.page]],
                            next=rows[cap.page-1][0] if len(rows)>cap.page else "")
            if op == "proof":
                return self.proof(db, src, key, params)
            if op != "graph":
                raise ValueError("unknown operation")
            return self.graph(db, src, key, params)

    @staticmethod
    def node(db, src, key):
        row = db.execute("SELECT label FROM node WHERE src=? AND id=?", (src, key)).fetchone()
        if not row:
            raise ValueError("unknown identity in view")
        review = db.execute("SELECT info FROM review WHERE id=?", (key,)).fetchone()
        return dict(id=key, label=row[0], review=json.loads(review[0]) if review else None)

    def proof(self, db, src, key, params):
        """Expand recorded warrants only. Each claim and rule occupies one slot."""
        cap = self.limits
        hops = int(params.get("hops", 1))
        if not 1 <= hops <= cap.hops:
            raise ValueError("depth outside inspection limit")
        focus = self.node(db, src, key)
        goal = (key, params["target"])
        nodes, edges, queue = {}, [], [(goal, 0)]
        gaps = set()
        labels = {key: focus["label"]}

        def claim(pair):
            if pair not in nodes:
                for term in pair:
                    if term not in labels:
                        labels[term] = self.node(db, src, term)["label"]
                nodes[pair] = dict(id=str(len(nodes)), pair=pair,
                                   label=" ⊆ ".join(labels[t] for t in pair), routes=[])
            return nodes[pair]

        claim(goal)
        for pair, level in queue:
            if level >= hops:
                gaps.add("hop limit")
                continue
            child, target = pair
            result = nodes[pair]
            # Existing detail keys index the subject, not the target.
            rows = db.execute("""SELECT body FROM detail WHERE src=? AND root=?
                AND tab='grounds' ORDER BY key LIMIT ?""", (src, child, cap.page + 1)).fetchall()
            if len(rows) > cap.page:
                gaps.add("warrant page limit")
            for row, in rows[:cap.page]:
                route = json.loads(row)
                if route["target"] != target:
                    continue
                if "evidence" in route:
                    result["routes"].append(route)
                    continue
                premises = list(map(tuple, route["premises"]))
                needed = set(premises).difference(nodes)
                if (len(nodes)+len(needed)+1 > cap.nodes or
                        len(edges)+len(premises)+1 > cap.edges):
                    gaps.add("graph limit")
                    continue
                rule = dict(id=str(len(nodes)), label="Transitivity", rule=route["rule"])
                nodes[route["rule"]] = rule
                result["routes"].append(route)
                edges.append(dict(child=rule["id"], parent=result["id"], mode="derived"))
                for premise in premises:
                    if premise not in nodes:
                        queue.append((premise, level+1))
                    edges.append(dict(child=claim(premise)["id"], parent=rule["id"], mode="support"))
            if not result["routes"]:
                gaps.add("support unavailable in window")
        # Remove leaves to flag even partial dependency cycles without recursion.
        pending = {n["id"]: set() for n in nodes.values()}
        for edge in edges:
            pending[edge["parent"]].add(edge["child"])
        while pending:
            leaves = {key for key, deps in pending.items() if not deps}
            if not leaves:
                gaps.add("cyclic support")
                break
            for leaf in leaves:
                del pending[leaf]
            for deps in pending.values():
                deps.difference_update(leaves)
        return dict(focus=focus, nodes=list(nodes.values()), edges=edges, gaps=sorted(gaps))

    def graph(self, db, src, key, params):
        cap = self.limits
        side = params.get("side", "parents")
        mode = params.get("mode", "all")
        hops = int(params.get("hops", 1))
        if side not in ("parents", "children") or mode not in ("direct", "derived", "all"):
            raise ValueError("bad direction or relationship")
        if not 1 <= hops <= cap.hops:
            raise ValueError("depth outside inspection limit")
        cursor = json.loads(params["after"]) if params.get("after") else {}
        if not isinstance(cursor, dict) or any(type(x) is not str for x in cursor.values()):
            raise ValueError("invalid position")
        modes = ("direct", "derived") if mode == "all" else (mode,)
        nodes = {key: self.node(db, src, key)}
        edges = []
        queue = [(key, 0)]
        resume = ""
        truncated = False
        for root, level in queue:
            positions = dict(cursor) if level == 0 else {}
            candidates = []
            for kind in modes:
                for other, in db.execute("""SELECT other FROM edge WHERE src=? AND side=?
                        AND root=? AND mode=? AND other>? ORDER BY other LIMIT ?""",
                        (src, side, root, kind, positions.get(kind, ""), cap.edges + 1)):
                    candidates.append((other, kind))
            for other, kind in sorted(candidates):
                if len(edges) >= cap.edges or (other not in nodes and len(nodes) >= cap.nodes):
                    truncated = True
                    if level == 0:
                        resume = json.dumps(positions, sort_keys=True)
                    break
                positions[kind] = other
                if other not in nodes:
                    nodes[other] = self.node(db, src, other)
                    if level+1 < hops:
                        queue.append((other, level+1))
                child, parent = (root, other) if side == "parents" else (other, root)
                edges.append(dict(child=child, parent=parent, mode=kind))
            if truncated:
                break
        return dict(nodes=list(nodes.values()), edges=edges, next=resume,
                    truncated=truncated, hops=hops, partial=bool(cursor))


def serve(catalog, port, *, stop=None, science=Path(".e007/e011/verified"),
          metrology=Path(".e007/e012/verified17"), receipt=None):
    work = None

    class LocalServer(HTTPServer):
        def get_request(self):
            sock, peer = super().get_request()
            sock.settimeout(5)
            return sock, peer


    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def local(self):
            host = f"127.0.0.1:{self.server.server_port}"
            return (self.headers.get_all("Host") == [host] and
                    self.headers.get_all("Origin", ["http://" + host]) == ["http://" + host]
                    and self.headers.get("Sec-Fetch-Site") in (None, "same-origin", "none"))

        def do_POST(self):
            nonlocal work
            if (not self.local() or not self.headers.get("Origin") or
                    self.headers.get("X-Workbench") != "1"):
                self.send_error(403)
                return
            if self.path != "/work":
                self.send_error(404)
                return
            if (self.headers.get_content_type() != "application/json" or
                    self.headers.get("Transfer-Encoding") or
                    len(self.headers.get_all("Content-Length", [])) != 1):
                self.send_error(400)
                return
            size = self.headers["Content-Length"]
            if not size.isascii() or not size.isdecimal() or len(size) > 5 or not 0 < int(size) <= 32768:
                self.send_error(413)
                return
            try:
                raw = self.rfile.read(int(size))
                if len(raw) != int(size):
                    raise ValueError("Truncated request")
                request = json.loads(raw.decode("utf-8"))
                if type(request) is not dict:
                    raise ValueError("Expected request object")
                if work is None:
                    # The offline readers check dependency versions in the baseline profile.
                    lib = ASSETS.parents[1] / ".venv/lib"
                    if lib.is_dir() and str(lib) not in sys.path:
                        sys.path.append(str(lib))
                    from .workbench import Workbench, PROOF
                    work = Workbench(science, metrology, receipt or PROOF)
                response = work.query(request)
                data = json.dumps(response, allow_nan=False).encode()
                if len(data) > 256 * 1024:
                    self.send_error(413, "Narrow this evidence request")
                    return
            except (ImportError, OSError, sqlite3.Error):
                data = json.dumps(dict(error="Reader unavailable. Check registry paths, history and pinned .venv/lib dependencies.")).encode()
            except (ValueError, KeyError, TypeError, IndexError, AttributeError, ArithmeticError, RecursionError) as exc:
                message = str(exc) if type(exc) is ValueError and "/" not in str(exc) else ""
                data = json.dumps(dict(error=message[:200] or "Check request fields, event and reader compatibility.")).encode()
            self.reply(data, "application/json")

        def do_GET(self):
            if not self.local():
                self.send_error(403)
                return
            url = urlsplit(self.path)
            if len(self.path) > 8192:
                self.send_error(414)
                return
            if url.path == "/api":
                try:
                    params = dict(parse_qsl(url.query, max_num_fields=12))
                    data = json.dumps(catalog.query(params)).encode()
                except (ValueError, KeyError, TypeError, sqlite3.Error, RecursionError):
                    self.send_error(400, "Incomplete or invalid request")
                    return
                if len(data) > 256 * 1024:
                    self.send_error(413, "Incomplete page")
                    return
                mime = "application/json"
            elif url.path in ("/", "/app.js", "/style.css", "/layout.js", "/viewer.js", "/requests.js", "/work.js", "/work.css"):
                name = url.path[1:] or "index.html"
                data = (ASSETS / name).read_bytes()
                mime = {"/": "text/html", "/style.css": "text/css", "/work.css": "text/css"}.get(url.path, "text/javascript")
            else:
                self.send_error(404)
                return
            self.reply(data, mime)

        def reply(self, data, mime):
            self.send_response(200)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Type", mime + "; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Cross-Origin-Resource-Policy", "same-origin")
            self.send_header("Referrer-Policy", "same-origin")
            self.send_header("Content-Security-Policy", "default-src 'self'; object-src 'none'; frame-ancestors 'none'")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass

    with LocalServer(("127.0.0.1", port), Handler) as http:
        print(f"http://127.0.0.1:{http.server_port}/", flush=True)
        try:
            if stop is None:
                http.serve_forever()
            else:
                http.timeout = 0.2
                while not stop.exists():
                    http.handle_request()
        except KeyboardInterrupt:
            pass
        finally:
            if work:
                work.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("--port", type=int, default=8765)
    for field, default in vars(Limits()).items():
        parser.add_argument("--" + field, type=int, default=default)
    parser.add_argument("--science", type=Path, default=Path(".e007/e011/verified"))
    parser.add_argument("--metrology", type=Path, default=Path(".e007/e012/verified17"))
    parser.add_argument("--receipt")
    args = vars(parser.parse_args())
    config = {key: args.pop(key) for key in ("science", "metrology", "receipt")}
    path = args.pop("index")
    port = args.pop("port")
    serve(Catalog(path, Limits(**args)), port, **config)


if __name__ == "__main__":
    main()
