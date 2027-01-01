"use strict";
const el = id => document.getElementById(id);
const OBO = "http://purl.obolibrary.org/obo/";
const short = id => id.startsWith(OBO) ? id.slice(OBO.length) : id;
const state = {root:"", sources:[], search:"", graph:"", details:{}};
const jobs = new Map();

function part(tag, text, parent) {
  const node = document.createElement(tag);
  node.textContent = text;
  parent.append(node);
  return node;
}

function link(parent, id, label, src=el("src").value) {
  const button = part("button", label, parent);
  button.onclick = () => {
    if (src !== el("src").value) {
      el("src").value = src;
      search();
    }
    select(id);
  };
  return button;
}

// Replace pages rather than retaining detached DOM, prior payloads or paths.
async function request(slot, params, render) {
  jobs.get(slot)?.abort();
  const token = new AbortController();
  jobs.set(slot, token);
  try {
    const url = "/api?" + new URLSearchParams({src:el("src").value,...params});
    const result = await fetch(url, {signal:token.signal, cache:"no-store"});
    if (!result.ok) throw Error("Request incomplete (" + result.status + ")");
    const data = await result.json();
    if (!token.signal.aborted) render(data);
  } catch (err) {
    if (!token.signal.aborted) el("message").textContent = err.message + ". Coverage incomplete.";
  } finally {
    if (jobs.get(slot) === token) jobs.delete(slot);
  }
}

function search(after="") {
  el("hits").replaceChildren();
  el("more").disabled = true;
  return request("search", {op:"search", q:el("q").value.trim(), after}, page=>{
    for (const hit of page.items) {
      const b = link(el("hits"),hit.id,hit.label);
      part("small",short(hit.id),b);
      if (hit.review && (!hit.review.structural_match || !hit.review.annotations_match)) b.className="warn";
    }
    if (!page.items.length) part("p","No matches in this release.",el("hits"));
    state.search = page.next;
    el("more").disabled = !page.next;
  });
}

function select(id) {
  state.root = id;
  el("message").textContent = "";
  graph();
  inspect();
}

function svg(tag, attrs, text="") {
  const n = document.createElementNS("http://www.w3.org/2000/svg",tag);
  for (const [k,v] of Object.entries(attrs)) n.setAttribute(k,v);
  n.textContent=text;
  return n;
}

const map = el("map"), world = el("world");
let panX=0, panY=0, scale=1, drag;
function transform() {
  world.setAttribute("transform","translate("+panX+" "+panY+") scale("+scale+")");
}
function zoom(factor,x=400,y=310) {
  const next = Math.min(5, Math.max(.25,scale*factor));
  panX = x - (x-panX)*next/scale;
  panY = y - (y-panY)*next/scale;
  scale=next;
  transform();
}
function point(e) {
  return new DOMPoint(e.clientX,e.clientY).matrixTransform(map.getScreenCTM().inverse());
}
map.onwheel=e=>{
  e.preventDefault();
  const p=point(e);
  zoom(e.deltaY<0?1.18:1/1.18,p.x,p.y);
};
map.onpointerdown=e=>{
  if(e.target.closest("g[role]")) return;
  map.setPointerCapture(e.pointerId);
  drag=point(e);
};
map.onpointermove=e=>{
  if(!drag) return;
  const p=point(e);
  panX+=p.x-drag.x; panY+=p.y-drag.y; drag=p;
  transform();
};
map.onlostpointercapture=()=>{drag=null;};
el("plus").onclick=()=>zoom(1.25);
el("minus").onclick=()=>zoom(.8);
el("fit").onclick=()=>{scale=1;panX=panY=0;transform();};

function draw(page) {
  const xy = new Map();
  const count=page.nodes.length-1;
  page.nodes.forEach((node,i)=>{
    const angle=2*Math.PI*(i-1)/count;
    xy.set(node.id,i?[400+292*Math.cos(angle),310+252*Math.sin(angle)]:[400,310]);
  });
  for (const edge of page.edges) {
    const [x1,y1]=xy.get(edge.child), [x2,y2]=xy.get(edge.parent);
    const line=svg("line",{x1,y1,x2,y2,class:edge.mode});
    line.append(svg("title",{},short(edge.child)+" subclass of "+short(edge.parent)+" · "+edge.mode));
    world.append(line);
  }
  for (const n of page.nodes) {
    const [x,y]=xy.get(n.id);
    const selected=n.id===state.root;
    const warn=n.review && (!n.review.structural_match || !n.review.annotations_match);
    const group=svg("g",{role:"button",tabindex:0,"aria-label":n.label,
      class:(selected?"focus ":"")+(warn?"warn":""),transform:"translate("+x+" "+y+")"});
    group.append(svg("title",{},n.label+" · "+n.id),svg("rect",{x:-87,y:-25,width:174,height:50,rx:9}),
      svg("text",{y:-3},n.label.length>21?n.label.slice(0,19)+"…":n.label),
      svg("text",{y:16},short(n.id).slice(0,21)));
    group.onclick=()=>select(n.id);
    group.onkeydown=e=>{if(e.key==="Enter")group.onclick();};
    world.append(group);
  }
}

function graph(after="") {
  if (!state.root) return;
  world.replaceChildren();
  el("fit").click();
  el("key").textContent=state.root;
  el("name").textContent="Loading neighborhood…";
  el("coverage").textContent="Incomplete";
  el("next").disabled=true;
  return request("graph",{op:"graph",id:state.root,mode:el("mode").value,
    side:el("side").value,hops:el("hops").value,after},page=>{
    const root=page.nodes[0];
    el("name").textContent=root.label;
    el("coverage").textContent=page.nodes.length+" nodes · "+page.edges.length+" edges · "+
      (page.truncated?"truncated — page or re-center":page.partial?"partial page":"within hop bound");
    el("next").disabled=!page.next;
    state.graph=page.next;
    draw(page);
  });
}

function record(parent, item, src) {
  const card=part("article","",parent);
  if(item.terms){
    part("strong",item.status+" · "+item.role,card);
    for (const value of item.terms){
      if (value.startsWith("<") || value.startsWith("_:")){
        const id=value.startsWith("<")?value.slice(1,-1):value;
        link(card,id,short(id),src);
      } else part("div",value,card);
    }
    part("small",item.id,card);
    if(item.assertion) part("small","Claim "+item.assertion,card);
  } else if(item.target) {
    part("strong",item.status,card);
    link(card,item.target,short(item.target),src);
    part("small",item.rule || item.evidence+" · "+item.check.join(" · "),card);
    for(const [child,parentId] of item.premises || [])
      link(card,child,short(child)+" ⊆ "+short(parentId),src);
  } else part("small",JSON.stringify(item),card);
}

function inspect(advance=false) {
  for (const [key,job] of jobs) if(key.startsWith("panel"))job.abort();
  const id=state.root;
  const tab=el("tab").value;
  const compare=tab==="compare";
  const outlet=el("records");
  outlet.replaceChildren();
  outlet.className=compare?"pair":"";
  el("review").textContent="";
  el("again").disabled=true;
  if(!id) return;
  if(!advance) state.details={};
  const sources=compare?state.sources:[el("src").value];
  if(compare) request("panelReview",{op:"review",id},data=>{
    const r=data.review;
    el("review").textContent=r?r.status+" · "+r.reason+" Annotations: "+
      (r.annotations_match?"match":"differ")+". Mapping disabled.":
      "No joint object-property review. Mapping disabled.";
  });
  for(const src of sources){
    const panel=part("div","",outlet);
    const source=state.meta.find(s=>s.name===src);
    part("strong",src+" · "+source.release,panel);
    part("small",source.sha256,panel);
    if(source.profile) part("small","Kernel revision "+source.tick+" · "+source.profile,panel);
    if(compare && id.startsWith("_:") && src!==el("src").value){
      part("p","Anonymous IDs are local to one graph.",panel);
      continue;
    }
    const after=state.details[src] || "";
    if(advance && !after) {
      part("p","End of this release.",panel);
      continue;
    }
    request("panel"+src,{op:"detail",src,id,tab:compare?"outgoing":tab,after},page=>{
      state.details[src]=page.next;
      if(page.next) el("again").disabled=false;
      if(!page.items.length) part("p","No indexed records in this panel.",panel);
      for(const item of page.items) record(panel,item,src);
      if(page.next) part("small","Partial · more records",panel);
    });
  }
}

el("find").onsubmit=e=>{e.preventDefault();search();};
el("more").onclick=()=>search(state.search);
el("next").onclick=()=>graph(state.graph);
el("again").onclick=()=>inspect(true);
el("tab").onchange=()=>inspect();
for(const id of ["mode","side","hops"])el(id).onchange=()=>graph();
el("expand").onclick=()=>graph();
el("src").onchange=()=>{
  const old=state.root;
  state.root="";
  world.replaceChildren();
  el("name").textContent="Select a search result";
  el("coverage").textContent=el("key").textContent="";
  el("next").disabled=true;
  inspect();
  search();
  if(old && !old.startsWith("_:")) select(old);
};
request("meta",{op:"sources"},data=>{
  state.meta=data.sources;
  state.sources=data.sources.map(s=>s.name);
  for(const r of data.sources) el("src").add(new Option(r.name+" · "+r.release,r.name));
  const cap=data.limits;
  el("limits").textContent="Read only · "+cap.nodes+" nodes / "+cap.edges+" edges / "+cap.hops+" hops max";
  el("hops").max=cap.hops;
  el("q").value=state.sources.includes("bfo")?"BFO_0000066":"root";
  search();
});
