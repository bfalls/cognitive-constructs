"use strict";

const el = id => document.getElementById(id);
const OBO = "http://purl.obolibrary.org/obo/";
const short = id => id.startsWith(OBO) ? id.slice(OBO.length) : id;
const state = {root:"", sources:[], search:"", graph:"", details:{}};

const jobs = createRequests(
  () => el("src").value,
  message => { el("message").textContent = message; }
);
const {request} = jobs;

function part(tag, text, parent) {
  const node = document.createElement(tag);
  node.textContent = text;
  parent.append(node);
  return node;
}

function link(parent, id, label, src=el("src").value) {
  const button = part("button", label, parent);
  button.dataset.term=id;
  button.dataset.source=src;
  return button;
}

// Results and records are replaced independently. Keep actions on the
// permanent containers so individual buttons never close over a page.
function follow(event) {
  const button=event.target.closest("button[data-term]");
  if(!button) return;
  const {source,term,action}=button.dataset;
  if(action==="explain") return explain(state.root,term);
  if(action==="evidence"){
    el("tab").value="evidence";
    el("layout").value="radial";
  }
  if(source!==el("src").value){
    el("src").value=source;
    search();
  }
  select(term);
}
el("hits").onclick=follow;
el("records").onclick=follow;
el("proof").onclick=follow;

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

const viewer = createViewer(el, {
  select,
  explain,
  showRoute: id => el("route"+id).scrollIntoView({block:"nearest"})
});

function draw(page) {
  const scene = layoutPage(page, el("layout").value);
  viewer.render(scene, state.root, short);
}

function explain(child,target){
  for(const kind of ["derived","direct","support"]){
    el(kind+"Filter").checked=true;
    viewer.show(kind,true);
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
  viewer.clear();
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
          link(card,n.pair[0],"Source evidence").dataset.action="evidence";
        }
      }
    }
    draw(page);
  });
}

function graph(after="",target="") {
  if (!state.root) return;
  viewer.clear();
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
    if(item.rule) link(card,item.target,"Explain conclusion",src).dataset.action="explain";
    link(card,item.target,short(item.target),src);
    part("small",item.rule || item.evidence+" · "+item.check.join(" · "),card);
    for(const [child,parentId] of item.premises || [])
      link(card,child,short(child)+" ⊆ "+short(parentId),src);
  } else part("small",JSON.stringify(item),card);
}

function inspect(advance=false) {
  jobs.cancel("panel");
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
  el(kind+"Filter").onchange=()=>viewer.show(kind,el(kind+"Filter").checked);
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
  jobs.cancel("graph");
  el("proof").replaceChildren();
  el("target").replaceChildren();
  viewer.clear();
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
