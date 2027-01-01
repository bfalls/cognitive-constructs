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
  if(id!==state.root) state.preferred="";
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
  const next = Math.min(5, Math.max(.02,scale*factor));
  panX = x - (x-panX)*next/scale;
  panY = y - (y-panY)*next/scale;
  scale=next;
  transform();
}
function point(e) {
  return new DOMPoint(e.clientX,e.clientY).matrixTransform(map.getScreenCTM().inverse());
}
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

function fit(){
  if(!world.childElementCount) return;
  const bounds=world.getBBox();
  scale=Math.min(1.55,760/bounds.width,580/bounds.height);
  panX=400-scale*(bounds.x+bounds.width/2);
  panY=310-scale*(bounds.y+bounds.height/2);
  transform();
}
el("fit").onclick=fit;
map.onwheel=e=>{
  e.preventDefault();
  const p=point(e);
  zoom(e.deltaY<0?1.18:1/1.18,p.x,p.y);
};

const ctx=document.createElement("canvas").getContext("2d");
ctx.font="600 16px system-ui";
function wrap(label){
  const lines=[];
  let line="";
  for(const word of label.split(/\s+/)){
    if(line && ctx.measureText(line+" "+word).width>190){
      lines.push(line);
      line="";
    }
    for(const char of word){
      if(ctx.measureText(line+char).width>195){
        lines.push(line);
        line="";
      }
      line+=char;
    }
    line+=" ";
  }
  return [...lines,line.trim()];
}

function arrange(nodes,edges,radial){
  const width=Math.max(...nodes.map(n=>n.w)), height=Math.max(...nodes.map(n=>n.h));
  if(radial){
    const count=nodes.length-1;
    const radius=Math.max(1.42,count/5.7);
    nodes.forEach((n,i)=>{
      const angle=2*Math.PI*(i-1)/Math.max(1,count)-Math.PI/2;
      n.x=i?radius*(width+42)*Math.cos(angle):0;
      n.y=i?radius*(height+62)*Math.sin(angle):0;
    });
    return;
  }
  // Collapse mutually reachable vertices to one rank, retaining every edge.
  const reach=new Map(nodes.map(n=>[n,new Set([n])]));
  for(const {a,b} of edges) reach.get(a).add(b);
  for(const k of nodes) for(const set of reach.values())
    if(set.has(k)) for(const v of reach.get(k)) set.add(v);
  for(const n of nodes) n.rank=0;
  for(let i=0;i<nodes.length;i++){
    let changed=false;
    for(const {a,b} of edges){
      if(!reach.get(b).has(a) && a.rank<=b.rank){
        a.rank=b.rank+1;
        changed=true;
      }
    }
    if(!changed) break;
  }
  const rows=new Map();
  for(const n of nodes){
    if(!rows.has(n.rank)) rows.set(n.rank,[]);
    rows.get(n.rank).push(n);
  }
  for(const row of rows.values()) row.forEach((n,i)=>{
    n.x=(i-(row.length-1)/2)*(width+80);
    n.y=n.rank*(height+84);
  });
}

function port(n,dx,dy){
  const t=Math.max(Math.abs(dx)/(n.w/2+2),Math.abs(dy)/(n.h/2+2),.001);
  return [n.x+dx/t,n.y+dy/t];
}

function activate(group,action){
  group.onclick=action;
  group.onkeydown=e=>{if(e.key==="Enter" || e.key===" "){e.preventDefault();action();}};
}

function draw(page) {
  world.replaceChildren();
  const proof=page.gaps!==undefined;
  const nodes=proof?page.nodes:page.nodes.map(n=>({...n}));
  const byId=new Map(nodes.map(n=>[n.id,n]));
  for(const n of nodes){
    n.lines=wrap(n.label);
    n.w=Math.max(n.review?206:130,...n.lines.map(s=>ctx.measureText(s).width+32));
    n.h=40+21*n.lines.length;
  }
  const edges=page.edges.map(e=>({...e,a:byId.get(e.child),b:byId.get(e.parent)}));
  const radial=el("layout").value==="radial";
  arrange(nodes,edges,radial);
  const occupied=nodes.map(n=>[n.x,n.y,n.w,n.h]);
  const labels=[];
  let lane=0;
  for(const {a,b,mode} of edges){
    const imported=proof && a.routes?.some(r=>r.evidence);
    const group=svg("g",{class:"relation "+mode+(imported?" direct":"")});
    const color=mode==="derived"?"derived":"direct";
    const caption=proof?(mode==="support"?"premise":"yields"):"subclass of";
    group.append(svg("title",{},a.label+" "+caption+" "+b.label));
    if(!proof && mode==="derived"){
      group.setAttribute("role","button");
      group.setAttribute("tabindex",0);
      group.setAttribute("aria-label","Explain "+a.label+" → "+b.label);
      activate(group,()=>explain(a.id,b.id));
    }
    let x=(a.x+b.x)/2, y=(a.y+b.y)/2, dx=0, dy=0;
    const skip=!radial && Math.abs(a.rank-b.rank)>1;
    const parallel=edges.some(e=>e.a===b && e.b===a || e.a===a && e.b===b && e.mode!==mode);
    if(a===b){
      x=a.x+a.w/2+54;
      y=a.y-44;
      group.append(svg("polyline",{points:[[a.x,a.y-a.h/2],[a.x,a.y-a.h/2-32],[x,a.y-a.h/2-32],[x,a.y],[a.x+a.w/2+2,a.y]].join(" "),
        "marker-end":"url(#"+color+")"}));
    }else if(skip || parallel){
      const sign=lane++%2?1:-1;
      x=sign*(Math.max(...nodes.map(n=>Math.abs(n.x)+n.w/2))+65+Math.floor((lane-1)/2)*48);
      const offset=(Math.floor((lane-1)/2)%3-1)*13;
      const start=port(a,x-a.x,0), end=port(b,x-b.x,0);
      start[1]+=offset;
      end[1]+=offset;
      if(proof){
        start[0]=a.x;
        start[1]=a.y-a.h/2-2;
      }
      group.append(svg("polyline",{points:[start,...(proof?[[a.x,start[1]-21],[x,start[1]-21]]:[[x,start[1]]]),[x,end[1]],end].join(" "),
        "marker-end":"url(#"+color+")"}));
    }else{
      const [x1,y1]=port(a,b.x-a.x,b.y-a.y),[x2,y2]=port(b,a.x-b.x,a.y-b.y);
      group.append(svg("line",{x1,y1,x2,y2,"marker-end":"url(#"+color+")"}));
      x=(x1+x2)/2;
      y=(y1+y2)/2;
      dx=x2-x1;
      dy=y2-y1;
    }
    if(skip) y+=26;
    const label=svg("text",{});
    for(const fraction of [0,.12,-.12,.24,-.24,.35,-.35]){
      const tx=x+dx*fraction, ty=y+dy*fraction;
      if(occupied.every(([cx,cy,w,h])=>Math.abs(cx-tx)>w/2+47 || Math.abs(cy-ty)>h/2+11)){
        x=tx;
        y=ty;
        break;
      }
    }
    for(const offset of [0,-22,22,-44,44,-66,66,-88,88]){
      if(occupied.every(([cx,cy,w,h])=>Math.abs(cx-x)>w/2+47 || Math.abs(cy-y-offset)>h/2+11)){
        y+=offset;
        break;
      }
    }
    occupied.push([x,y,94,21]);
    label.setAttribute("x",x);
    label.setAttribute("y",y+4);
    label.textContent=caption;
    labels.push([group,label]);
    world.append(group);
  }
  for(const [group,label] of labels) group.append(label);
  for(const n of nodes){
    const selected=proof?n===nodes[0]:n.id===state.root;
    const warn=n.review?.status==="unresolved";
    const conflict=n.review?.status==="conflict";
    const kind=n.rule?"rule":n.routes?.length?n.routes.some(r=>r.rule)?"deduced":"reported":"";
    const group=svg("g",{role:"button",tabindex:0,"aria-label":n.label,
      class:[selected?"focus":"",warn?"warn":conflict?"conflict":"",kind].join(" "),transform:"translate("+n.x+" "+n.y+")"});
    group.append(svg("title",{},n.label+" · "+(n.rule||n.pair?.join(" → ")||n.id)),
      svg("rect",{x:-n.w/2,y:-n.h/2,width:n.w,height:n.h,rx:10}));
    n.lines.forEach((line,i)=>group.append(svg("text",{y:22+i*21-n.h/2},line)));
    const sub=n.rule?"Rule · "+n.rule.slice(7,15):n.pair?
      n.routes.length>1?n.routes.length+" warrants":n.routes.map(r=>r.rule?"Derived":"Imported").join("")||"Unexpanded":
      (warn||conflict?"◇ "+n.review.status+" · ":"")+short(n.id).slice(0,19);
    const subtitle=svg("text",{class:"subtitle",y:n.h/2-12},sub);
    group.append(subtitle);
    activate(group,()=>proof?el("route"+n.id).scrollIntoView({block:"nearest"}):select(n.id));
    world.append(group);
  }
  fit();
}

function explain(child,target){
  for(const kind of ["derived","direct","support"]){
    el(kind+"Filter").checked=true;
    world.classList.remove("hide-"+kind);
  }
  if(child!==state.root){
    state.root=child;
    inspect();
  }
  el("layout").value="justification";
  el("side").value="parents";
  el("mode").value="all";
  graph("",target);
}

function trace(target){
  world.replaceChildren();
  el("proof").replaceChildren();
  el("coverage").textContent="Loading warrants…";
  state.preferred=target;
  const paged=!el("next").disabled || state.partial;
  return request("graph",{op:"proof",id:state.root,target,hops:el("hops").value},page=>{
    el("name").textContent=page.focus.label;
    el("target").selectedOptions[0].textContent=page.nodes[0].label.replace(" ⊆ "," → ");
    el("coverage").textContent=page.nodes.length+" nodes · "+page.edges.length+" links · "+(paged?"Partial conclusions · ":"")+
      (page.gaps.length?"Incomplete · "+page.gaps.join(", "):"Recorded support");
    const info=state.meta.find(s=>s.name===el("src").value);
    const panel=el("proof");
    part("h2","Recorded warrants",panel);
    part("small",info.name+" · "+info.release+" · revision "+info.tick,panel);
    part("small",info.sha256,panel);
    for(const n of page.nodes){
      const card=part("article","",panel);
      card.id="route"+n.id;
      part("strong",n.label.replace(" ⊆ "," → "),card);
      if(n.rule) part("small",n.rule,card);
      for(const r of n.routes||[]){
        if(r.rule){
          part("div","Subclass transitivity · "+r.rule,card);
          for(const pair of r.premises){
            const premise=page.nodes.find(p=>p.pair && p.pair.every((t,i)=>t===pair[i]));
            part("small","← "+premise.label,card);
          }
        }else{
          part("div","Imported · "+r.check.join(" · "),card);
          part("small","Silver assertion "+r.evidence,card);
          part("button","Source evidence",card).onclick=()=>{
            el("tab").value="evidence";
            el("layout").value="radial";
            select(n.pair[0]);
          };
        }
      }
    }
    draw(page);
  });
}

function graph(after="",target="") {
  if (!state.root) return;
  world.replaceChildren();
  const proof=el("layout").value==="justification";
  el("proof").replaceChildren();
  el("goal").hidden=el("supportKey").hidden=!proof;
  for(const id of ["side","mode"]) el(id).disabled=proof;
  el("target").replaceChildren();
  el("key").textContent=state.root;
  el("name").textContent="Loading neighborhood…";
  el("coverage").textContent="Incomplete";
  el("next").disabled=true;
  state.partial=false;
  if(proof && target){
    el("target").add(new Option(short(state.root)+" → "+short(target),target));
    return trace(target);
  }
  return request("graph",{op:"graph",id:state.root,mode:proof?"derived":el("mode").value,
    side:proof?"parents":el("side").value,hops:proof?1:el("hops").value,after},page=>{
    const root=page.nodes[0];
    el("name").textContent=root.label;
    el("coverage").textContent=page.nodes.length+" nodes · "+page.edges.length+" edges · "+
      (page.truncated?"truncated — page or re-center":page.partial?"partial page":"within hop bound");
    el("next").disabled=!page.next;
    state.partial=page.partial;
    state.graph=page.next;
    if(proof){
      for(const edge of page.edges){
        const parent=page.nodes.find(n=>n.id===edge.parent);
        el("target").add(new Option(root.label+" → "+parent.label,parent.id));
      }
      if(page.edges.length){
        if([...el("target").options].some(o=>o.value===state.preferred)) el("target").value=state.preferred;
        return trace(el("target").value);
      }
      el("coverage").textContent="No derived parents in this window";
      el("goal").hidden=true;
    }
    draw(page);
  });
}

function record(parent, item, src) {
  const card=part("article","",parent);
  if(item.terms){
    if(["deferred","conflict","quarantined"].includes(item.status)) card.className=item.status;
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
    if(item.rule) part("button","Explain conclusion",card).onclick=()=>explain(state.root,item.target);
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
for(const id of ["layout","mode","side"])el(id).onchange=()=>graph();
el("target").onchange=()=>trace(el("target").value);
for(const kind of ["direct","derived","support"]){
  el(kind+"Filter").onchange=()=>world.classList.toggle("hide-"+kind,!el(kind+"Filter").checked);
}
function expand(){
  if(el("layout").value==="justification" && el("target").value) return trace(el("target").value);
  return graph();
}
el("expand").onclick=expand;
el("hops").onchange=expand;
el("src").onchange=()=>{
  const old=state.root;
  state.preferred="";
  state.root="";
  jobs.get("graph")?.abort();
  el("proof").replaceChildren();
  el("target").replaceChildren();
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
