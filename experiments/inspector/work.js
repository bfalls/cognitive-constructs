"use strict";

(() => {
  const by = id => document.getElementById(id);
  const main = document.querySelector("main");
  const desk = by("desk"), answer = by("answer"), entry = by("command"), epoch = by("epoch");
  let pending, identity, previous, history = [], fields, books = [];
  const node = (parent, tag, text = "") => {
    const item = document.createElement(tag);
    item.textContent = text;
    parent.append(item);
    return item;
  };
  function button(parent, label, action) {
    const b = node(parent, "button", label);
    b.type = "button";
    b.onclick = action;
    return b;
  }
  function cancel() {
    pending?.abort();
    pending = null;
    answer.replaceChildren();
    by("feedback").textContent = "";
  }
  function reset() {
    cancel();
    identity = previous = null;
    by("scope").replaceChildren();
  }
  function mark(view) {
    for (const b of by("tools").children) b.setAttribute("aria-pressed", b.dataset.view === view);
    main.hidden = view !== "graph";
    desk.hidden = !main.hidden;
    by("lab").hidden = view !== "measure";
  }
  function navigate(view) {
    cancel();
    mark(view);
    if (view === "graph") return;
    window.scrollTo(0,0);
    if (view === "measure") {
      run({command:"form"});
    } else if (view === "why") {
      why();
    } else {
      issue(view === "search" ? "search metre" : view);
    }
  }
  for (const b of by("tools").children) b.onclick = () => navigate(b.dataset.view);
  for (const id of ["events","sources","rules","boundary"]) by(id).onclick = () => issue(id);
  epoch.onchange = () => { reset(); issue("events"); };

  function issue(text) {
    const command = text.trim();
    if (command === "why" || command === "why?") return why();
    if (command === "measure") return navigate("measure");
    mark(command === "coverage" ? "coverage" : /^(search|describe|ontology)\b/.test(command) ? "search" : "help");
    entry.value = command;
    history = [command, ...history.filter(t => t !== command)].slice(0, 12);
    by("recent").replaceChildren();
    for (const item of history) button(by("recent"), item, () => issue(item));
    run({command});
  }
  by("prompt").onsubmit = e => {e.preventDefault(); issue(entry.value);};
  for (const sample of ["describe centimetre","convert 100 cm to m","convert 1 mg to kg","convert 1 ms to s","help"])
    button(by("examples"), sample, () => issue(sample));

  function why() {
    mark("why");
    if (previous) run(previous, true);
    else run({command:"sources"});
  }
  async function post(body, signal) {
    const response = await fetch("/work", {method:"POST", signal, cache:"no-store",
      headers:{"Content-Type":"application/json","X-Workbench":"1"},
      body:JSON.stringify({...body, event:epoch.value ? Number(epoch.value) : null, identity:identity ?? undefined})});
    if (!response.ok) throw Error("Request rejected · " + response.status);
    const payload = await response.json();
    if (payload.error) throw Error(payload.error);
    return payload;
  }
  async function run(body, explain=false) {
    cancel();
    const job = pending = new AbortController();
    by("feedback").textContent = "Checking registry…";
    try {
      const response = await post(body, job.signal);
      if (pending !== job || job.signal.aborted) return;
      identity = response.identity;
      const r = response.result;
      const command = body.command;
      by("feedback").textContent = "";
      by("scope").replaceChildren();
      node(by("scope"), "strong", (identity.historical ? "Historical" : "Live") + " · event " + identity.event);
      node(by("scope"), "small", "Active " + identity.active.event + " · " +
        (identity.receipt ? "Receipt verified" : "Measurements unavailable"));
      tree(by("scope"), "Registry identity", identity);
      if (command === "form") {
        fields = r;
        by("demo").disabled = by("clear").disabled = false;
        if (!books.length) edit([]);
      } else if (command === "demo") {
        clear();
        edit(r);
        by("unit").value = "m";
        by("feedback").textContent = "Synthetic reports loaded. Check the target and model before evaluation.";
      } else if (command === "scope") {
        by("scopeCode").textContent = r.scope;
      } else {
        if (command.startsWith("convert ") || command === "measure" || r.subject) previous = body;
        render(r, body, explain);
        if (command === "measure" || body.offset || command.startsWith("describe "))
          answer.scrollIntoView({block:"start"});
      }
    } catch (error) {
      if (pending !== job || job.signal.aborted) return;
      reset();
      by("feedback").textContent = error.message + " · Try again with a verified event.";
    } finally {
      if (pending === job) pending = null;
    }
  }

  function tree(parent, key, value, open=false) {
    const name = key.replaceAll("_"," ");
    if (value === null || typeof value !== "object") {
      const line = node(parent,"div");
      node(line,"b",name + " ");
      if (typeof value === "string" && /^https?:\/\/[^<>\s]+$/.test(value)) {
        button(line,value,()=>issue("describe " + value));
      } else node(line,"span",value ?? "Unspecified");
      return;
    }
    const group = node(parent,"details");
    const pairs = Object.entries(value);
    node(group,"summary", name + " · " + pairs.length);
    function populate() {
      if (!group.open || group.childElementCount > 1) return;
      let cursor = 0;
      function more() {
        const end = Math.min(cursor + 10,pairs.length);
        for (;cursor<end;cursor++) {
          const [field,child] = pairs[cursor];
          tree(group,field,child);
        }
        if (cursor < pairs.length) {
          const next = button(group,"More fields · "+(pairs.length-cursor)+" remaining",()=>{
            next.remove();
            more();
          });
        }
      }
      more();
    }
    group.ontoggle = populate;
    group.open = open;
    populate();
  }
  // Reuse the inspector layout, keeping predicate labels independent of subclass edges.
  function relationships(r) {
    const rows = r.statements.items.filter(row=>/^<https?:\/\/[^<>]+>$/.test(row.object));
    if (!rows.length) return;
    const box = node(answer,"details");
    node(box,"summary","Publisher links on this page · " + rows.length);
    const diagram = svg("svg",{role:"img","aria-label":"Reported outgoing predicates"});
    box.append(diagram);
    const nodes = [r.subject,...rows.map(row=>row.object.slice(1,-1))].map((iri,i)=>({
      id:String(i),label:iri.split(/[/#]/).pop().slice(0,28),iri
    }));
    const edges = rows.map((row,i)=>({child:"0",parent:String(i+1),mode:"reported",
      predicate:row.predicate.split(/[/#]/).pop()}));
    const scene = layoutPage({nodes,edges},"hierarchical");
    const left = Math.min(...scene.nodes.map(n=>n.x-n.w/2))-30;
    const top = Math.min(...scene.nodes.map(n=>n.y-n.h/2))-20;
    const width = Math.max(...scene.nodes.map(n=>n.x+n.w/2))-left+30;
    const height = Math.max(...scene.nodes.map(n=>n.y+n.h/2))-top+20;
    diagram.setAttribute("viewBox",[left,top,width,height].join(" "));
    diagram.setAttribute("width",width);
    diagram.setAttribute("height",height);
    for (const edge of scene.edges) {
      const line = edge.points ? svg("polyline",{points:edge.points}) : svg("line",edge.segment);
      diagram.append(line);
      const text = svg("text",{x:edge.labelX,y:edge.labelY});
      text.textContent=edge.predicate;
      diagram.append(text);
    }
    for (const n of scene.nodes) {
      const group = svg("g",{transform:"translate("+n.x+" "+n.y+")",role:"button",tabindex:"0"});
      group.append(svg("rect",{x:-n.w/2,y:-n.h/2,width:n.w,height:n.h,rx:6}));
      const title = svg("title",{});
      title.textContent = n.iri;
      group.append(title);
      n.lines.forEach((line,i)=>{
        const label = svg("text",{x:0,y:5+20*(i-(n.lines.length-1)/2)});
        label.textContent = line;
        group.append(label);
      });
      group.onclick = ()=>issue("describe "+n.iri);
      group.onkeydown = e=>{if (e.key==="Enter") group.onclick();};
      diagram.append(group);
    }
  }
  function render(r, body, explain) {
    const cmd = body.command;
    node(answer,"small", (identity.historical ? "Historical " : "Active ") + identity.event + " / " + cmd);
    if (r.events) {
      epoch.length = 1;
      for (const e of r.events) {
        const label = "Event " + e.seq + " · " + e.action + (e.revoked ? " · revoked" : "");
        epoch.add(new Option(label,e.seq));
        epoch.lastElementChild.disabled = !!e.revoked;
        const row = node(answer,"article");
        button(row,label,()=>{epoch.value=e.seq; epoch.onchange();}).disabled = !!e.revoked;
        node(row,"small", e.manifest);
        node(row,"small",e.passed === 1 ? "Validation passed" : "Validation unavailable or failed");
        tree(row,"Validation",e);
      }
      if (body.offset) button(answer,"Earlier events",()=>run({...body,offset:body.offset-100}));
      if ((body.offset || 0) + r.events.length < r.event_count)
        button(answer,"Later events",()=>run({...body,offset:(body.offset || 0)+100}));
      if (identity.historical && ![...epoch.options].some(o=>o.value === String(identity.event)))
        epoch.add(new Option("Selected event " + identity.event,identity.event));
      epoch.value = identity.historical ? identity.event : "";
      tree(answer,"Releases for selected event",r.releases,true);
      return;
    }
    if (r.status) node(answer,"h2",r.status);
    if (cmd === "coverage") node(answer,"p","Roles overlap. Scoped descriptions count each source separately. A mapping decision is scoped to a unit and quantity kind.");
    if (cmd === "help") node(answer,"p","Try search unit inch, search property symbol or convert 1/3 cm to m as Length. Symbols are case sensitive. Use events to change the historical scope.");
    if (cmd === "measure") node(answer,"small","Private report · "+body.mode+" · target "+body.unit);
    if (r.reason) node(answer,"p",r.reason);
    if (r.assessment) node(answer,"p",r.assessment);
    if (r.items) {
      node(answer,"small",r.total + " subjects · " + r.items.length + " on this page");
      for (const item of r.items) {
        const row = node(answer,"article");
        button(row,[item.label,...new Set(item.labels)].join(" · "),()=>issue("describe " + item.iri));
        node(row,"small",item.roles.flat().join(", ") + " · " + item.status.join(", ") + " · " + item.iri);
      }
    }
    if (r.subject) {
      node(answer,"h2",r.subject);
      if (r.next || r.statements.next) node(answer,"small","Partial evidence · use Next page for later statements.");
      button(answer,"Find related names",()=>issue("search " + r.subject.split("/").pop()));
      if (r.subject.startsWith(OBO) && state.sources.length) {
        button(answer,"Check identifier in frozen core",()=>{
          navigate("graph");
          el("q").value=r.subject;
          search();
        });
      }
      for (const m of r.testimony) {
        node(answer,"small","Source · "+m.source);
        node(answer,"strong",m.roles.join(", ")+" · "+m.status);
        node(answer,"small",m.aliases.join(" · "));
        for (const text of m.description) node(answer,"p",text);
      }
      node(answer,"p",r.note);
      if (!r.mappings.length) node(answer,"small","No unit decision for this subject.");
      for (const grant of r.mappings)
        node(answer,"h3",grant.assertion.status + " · " + grant.assertion.reason);
      for (const [key,value] of Object.entries(r.interpretation))
        if (key !== "factor" && key !== "scientific" && key !== "offset" && value)
          tree(answer,key,value,true);
      tree(answer,"Scoped interpretation including reported factors",r.interpretation);
      tree(answer,"Publishers",r.publishers,explain);
      tree(answer,"Mapping justifications",r.mappings,explain);
      node(answer,"h3","Named statements · " + r.statements.total);
      relationships(r);
      for (const row of r.statements.items) {
        const box = node(answer,"article");
        button(box,row.predicate,()=>issue("describe "+row.predicate));
        if (/^<https?:\/\/[^<>]+>$/.test(row.object))
          button(box,row.object.slice(1,-1),()=>issue("describe "+row.object.slice(1,-1)));
        else node(box,"p",row.object);
        node(box,"small",row.source);
      }
    }
    for (const choice of r.choices || []) button(answer,choice.label,()=>issue(choice.command));
    if (cmd.startsWith("convert ") || cmd === "measure" || r.subject) {
      if (r.output) {
        tree(answer,"Exact output",r.output,true);
        if (r.output.uncertainty) tree(answer,"Uncertainty",r.output.uncertainty,true);
      }
      if (r.arithmetic) tree(answer,"Arithmetic only",r.arithmetic,true);
      if (r.decimal_preview) tree(answer,"Decimal preview",r.decimal_preview);
      if (!explain) button(answer,"Why? Open evidence",why);
      if (r.requested_units) {
        for (const iri of r.requested_units)
          button(answer,"Inspect "+iri.split("/").pop(),()=>issue("describe "+iri));
      }
      if (cmd === "measure") button(answer,"Inspect licensed operations",()=>issue("rules"));
    }
    for (const [key,value] of Object.entries(r)) {
      if (["items","status","assessment","reason","choices","next","total","output","arithmetic","decimal_preview"].includes(key) || r.subject) continue;
      tree(answer,key,value,cmd === "coverage" || explain || ["commands","records","acquired","mappings","metrology","arithmetic","output","distinct_subjects_by_role"].includes(key));
    }
    if (r.subject) body = {...body,command:"describe " + r.subject};
    if (body.offset) button(answer,"Previous page",()=>run({...body,offset:body.offset-10},explain));
    if (r.next || r.statements?.next || r.interpretations?.next || r.relations?.next)
      button(answer,"Next page",()=>run({...body,offset:(body.offset || 0)+10},explain));
    tree(answer,"Manifest and validation scope",identity,explain);
  }

  // Field names, group membership and permitted enum values come from the report types.
  function editor(parent, schema, source={}) {
    const readers = [];
    for (const [key,meta] of Object.entries(schema)) {
      if (meta.fields) {
        const box = node(parent,"details");
        node(box,"summary",key);
        box.open = meta.required || !!source[key];
        const read = editor(box,meta.fields,source[key]);
        readers.push(row=>{
          const value = read();
          if (meta.required || Object.keys(value).length) row[key]=value;
        });
        continue;
      }
      const label = node(parent,"label",key + (meta.required ? " *" : ""));
      const list = meta.type === "tuple", pairs = key === "conditions" && list;
      const choices = meta.type === "bool" ? ["true","false"] : meta.choices;
      const input = node(label,choices.length ? "select" : list ? "textarea" : "input");
      if (choices.length) {
        input.add(new Option("Unspecified",""));
        for (const v of choices) input.add(new Option(v,v));
      }
      if (list) input.placeholder = pairs ? "name=value per line" : "One per line, [] for known empty";
      const initial = source[key];
      if (initial != null) input.value = list ?
        initial.map(v=>pairs?v.join("="):v).join("\n") || "[]" : initial;
      readers.push(row=>{
        const text = input.value.trim();
        if (!text) return;
        if (list) row[key] = text === "[]" ? [] : text.split("\n").map(v=>pairs?v.split("="):v);
        else if (meta.type === "int") {
          if (!/^-?\d+$/.test(text) || !Number.isSafeInteger(Number(text))) throw Error("Check integer "+key);
          row[key] = Number(text);
        } else if (meta.type === "bool") row[key] = text === "true";
        else row[key] = text;
      });
    }
    return () => {
      const row = {};
      for (const read of readers) read(row);
      return row;
    };
  }
  function operation() {
    const mode = by("operation").value;
    by("inputs").lastElementChild.hidden = !["compare","difference"].includes(mode);
    by("model").hidden = mode !== "difference";
  }
  function edit(rows) {
    by("inputs").replaceChildren();
    books = [0,1].map(i=>{
      const group = node(by("inputs"),"fieldset");
      node(group,"legend","Report " + (i+1));
      return editor(group,fields,rows[i]);
    });
    operation();
  }
  function clear() {
    reset();
    by("reports").reset();
    by("scopeCode").textContent = "";
    edit([]);
  }
  by("demo").disabled = true;
  by("clear").disabled = true;
  by("demo").onclick = ()=>run({command:"demo"});
  by("clear").onclick = clear;
  by("operation").onchange = operation;
  by("reports").oninput = event => {
    cancel();
    previous = null;
    if (by("inputs").contains(event.target)) by("scopeCode").textContent = "";
  };
  by("bind").onclick = () => {
    try { run({command:"scope",reports:[books[0]()]}); }
    catch(err) {by("feedback").textContent=err.message;}
  };
  by("reports").onsubmit = e=>{
    e.preventDefault();
    try {
      const mode = by("operation").value;
      const reports = books.slice(0,["compare","difference"].includes(mode)?2:1).map(read=>read());
      const body = {command:"measure",mode,reports,unit:by("unit").value.trim()};
      if (mode === "difference") {
        const model = Object.fromEntries(new FormData(e.target));
        model.complete = model.complete === "on";
        model.assumptions = model.assumptions.split("\n").map(s=>s.trim());
        model.sensitivities = model.sensitivities.split(",").map(s=>s.trim());
        body.model = model;
      }
      run(body);
    } catch(err) {by("feedback").textContent=err.message;}
  };
  window.addEventListener("pagehide",()=>{
    if (fields) clear();
    else reset();
  });
  document.addEventListener("visibilitychange",()=>{if (document.hidden) reset();});
  setInterval(async()=>{
    if (!identity || pending || desk.hidden) return;
    const scope = identity;
    try {
      await post({command:"check"});
    } catch {
      if (scope === identity) reset();
    }
  },5000);
})();
