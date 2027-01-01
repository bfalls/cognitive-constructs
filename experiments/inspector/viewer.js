"use strict";

function svg(tag, attrs) {
  const n = document.createElementNS("http://www.w3.org/2000/svg",tag);
  for (const [k,v] of Object.entries(attrs)) n.setAttribute(k,v);
  return n;
}

function createViewer(el, actions) {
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

  // Delegate gestures once. No listener captures a node, a proof or layout data.
  function activate(event) {
    const group=event.target.closest("g[role]");
    if(!group) return;
    const {child,parent,route,id}=group.dataset;
    if(parent!==undefined) actions.explain(child,parent);
    else if(route!==undefined) actions.showRoute(route);
    else actions.select(id);
  }
  world.onclick=activate;
  world.onkeydown=event=>{
    if(event.key==="Enter" || event.key===" "){
      event.preventDefault();
      activate(event);
    }
  };

  function setText(element,value){
    if(!element.firstChild) element.append(document.createTextNode(value));
    else element.firstChild.data=value;
  }

  // Spare shapes have no record text or actions. Each pool grows only to
  // the largest single window seen, even when a hub alternates with a leaf.
  const vertices=[], relations=[];
  function clear(){
    for(const group of world.children){
      for(const key of Object.keys(group.dataset)) delete group.dataset[key];
      group.removeAttribute("aria-label");
      for(const text of group.querySelectorAll("title,text")) setText(text,"");
      if(group.classList.contains("relation")) relations.push(group);
      else vertices.push(group);
    }
    world.replaceChildren();
  }

  function render({nodes,edges,proof},root,short){
    if(world.childElementCount) clear();
    for(const {a,b,mode,points,segment,labelX,labelY} of edges){
      const group=relations.pop() || svg("g",{});
      const imported=proof && a.routes?.some(r=>r.evidence);
      group.setAttribute("class","relation "+mode+(imported?" direct":""));
      const color=mode==="derived"?"derived":"direct";
      const caption=proof?(mode==="support"?"premise":"yields"):"subclass of";
      const tag=points?"polyline":"line";
      if(group.children[1]?.localName!==tag){
        group.replaceChildren(svg("title",{}),svg(tag,{}),svg("text",{}));
      }
      const [title,path,label]=group.children;
      setText(title,a.label+" "+caption+" "+b.label);
      path.setAttribute("marker-end","url(#"+color+")");
      if(points) path.setAttribute("points",points);
      else for(const [key,value] of Object.entries(segment)) path.setAttribute(key,value);
      label.setAttribute("x",labelX);
      label.setAttribute("y",labelY);
      setText(label,caption);
      if(!proof && mode==="derived"){
        group.setAttribute("role","button");
        group.setAttribute("tabindex",0);
        group.setAttribute("aria-label","Explain "+a.label+" → "+b.label);
        group.dataset.child=a.id;
        group.dataset.parent=b.id;
      }else{
        group.removeAttribute("role");
        group.removeAttribute("tabindex");
      }
      world.append(group);
    }
    for(const n of nodes){
      const selected=proof?n===nodes[0]:n.id===root;
      const warn=n.review?.status==="unresolved";
      const conflict=n.review?.status==="conflict";
      const kind=n.rule?"rule":n.routes?.length?n.routes.some(r=>r.rule)?"deduced":"reported":"";
      const group=vertices.pop() || svg("g",{role:"button",tabindex:0});
      group.setAttribute("aria-label",n.label);
      group.setAttribute("class",[selected?"focus":"",warn?"warn":conflict?"conflict":"",kind].join(" "));
      group.setAttribute("transform","translate("+n.x+" "+n.y+")");
      if(proof) group.dataset.route=n.id;
      else group.dataset.id=n.id;
      if(!group.firstChild) group.append(svg("title",{}),svg("rect",{rx:10}),svg("text",{class:"subtitle"}));
      const title=group.firstChild, rect=group.children[1], subtitle=group.lastChild;
      setText(title,n.label+" · "+(n.rule||n.pair?.join(" → ")||n.id));
      rect.setAttribute("x",-n.w/2);
      rect.setAttribute("y",-n.h/2);
      rect.setAttribute("width",n.w);
      rect.setAttribute("height",n.h);
      while(group.childElementCount>n.lines.length+3) subtitle.previousSibling.remove();
      while(group.childElementCount<n.lines.length+3) group.insertBefore(svg("text",{}),subtitle);
      n.lines.forEach((line,i)=>{
        const text=group.children[i+2];
        text.setAttribute("y",22+i*21-n.h/2);
        setText(text,line);
      });
      const sub=n.rule?"Rule · "+n.rule.slice(7,15):n.pair?
        n.routes.length>1?n.routes.length+" warrants":n.routes.map(r=>r.rule?"Derived":"Imported").join("")||"Unexpanded":
        (warn||conflict?"◇ "+n.review.status+" · ":"")+short(n.id).slice(0,19);
      subtitle.setAttribute("y",n.h/2-12);
      setText(subtitle,sub);
      world.append(group);
    }
    fit();
  }
  function show(kind,visible){
    world.classList.toggle("hide-"+kind,!visible);
  }
  return {clear,render,show};
}
