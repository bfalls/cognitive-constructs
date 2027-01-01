"""Manage one detached evaluation reader per checkout on macOS and Linux."""
import argparse
import fcntl
from pathlib import Path
import select
import subprocess
import sys
import time

from .service import Catalog, serve

HOME_DIR = Path(".e007")
INDEX = HOME_DIR / "real-validated.sqlite"
LOG = HOME_DIR / "inspector.log"
STOP = HOME_DIR / "inspector.stop"


def idle(lock):
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except BlockingIOError:
        return False


def manage(action, port):
    HOME_DIR.mkdir(exist_ok=True)
    # Serialize commands separately so a stop cannot race startup or a restart.
    with (HOME_DIR / "inspector.control").open("a") as control, (
            HOME_DIR / "inspector.lock").open("a") as lock:
        fcntl.flock(control, fcntl.LOCK_EX)
        free = idle(lock)
        if action == "stop":
            if free:
                print("Inspector already stopped.")
                return
            STOP.touch()
            deadline = time.monotonic() + 6
            while not idle(lock):
                if time.monotonic() >= deadline:
                    raise SystemExit("Stop requested but still busy. Check " + str(LOG))
                time.sleep(0.05)
            STOP.unlink(missing_ok=True)
            print("Inspector stopped.")
            return
        if not free:
            print("Inspector already running. See " + str(LOG))
            return
        if not INDEX.is_file():
            raise SystemExit(f"Missing {INDEX}. See experiments/inspector/README.md")
        STOP.unlink(missing_ok=True)
        # The child inherits the live lock. No saved PID or port-based kill.
        with LOG.open("a") as log:
            child = subprocess.Popen(
                [sys.executable, "-B", "-m", __spec__.name, "serve", "--port", str(port)],
                start_new_session=True, pass_fds=(lock.fileno(),),
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=log, text=True)
            with child.stdout as output:
                if select.select([output], [], [], 6)[0]:
                    url = output.readline().strip()
                    if url.startswith("http://127.0.0.1:"):
                        return url
                if child.poll() is None:
                    child.terminate()
                child.wait()
                raise SystemExit("Inspector failed to start. Check " + str(LOG))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("start", "stop", "serve"))
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.action == "serve":
        serve(Catalog(INDEX), args.port, stop=STOP)
    else:
        url = manage(args.action, args.port)
        if url:
            print("Inspector running at", url)
            opener = "open" if sys.platform == "darwin" else "xdg-open"
            try:
                subprocess.Popen([opener, url], start_new_session=True,
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL)
            except OSError:
                print("Open the URL above manually.", file=sys.stderr)
