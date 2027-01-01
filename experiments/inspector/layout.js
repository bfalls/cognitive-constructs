"use strict";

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

// Take ownership of the bounded response for this draw. Geometry is
// temporary and is never stored on navigation state or SVG elements.
function layoutPage(page, layout) {
  const proof=page.gaps!==undefined;
  const nodes=page.nodes;
  const byId=new Map(nodes.map(n=>[n.id,n]));
  for(const n of nodes){
    n.lines=wrap(n.label);
    n.w=Math.max(n.review?206:130,...n.lines.map(s=>ctx.measureText(s).width+32));
    n.h=40+21*n.lines.length;
  }
  const edges=page.edges.map(e=>({...e,a:byId.get(e.child),b:byId.get(e.parent)}));
  const radial=layout==="radial";
  arrange(nodes,edges,radial);
  const occupied=nodes.map(n=>[n.x,n.y,n.w,n.h]);

  let lane=0;
  for(const edge of edges){
    const {a,b,mode}=edge;
    let x=(a.x+b.x)/2, y=(a.y+b.y)/2, dx=0, dy=0;
    const skip=!radial && Math.abs(a.rank-b.rank)>1;
    const parallel=edges.some(e=>e.a===b && e.b===a || e.a===a && e.b===b && e.mode!==mode);
    if(a===b){
      x=a.x+a.w/2+54;
      y=a.y-44;
      edge.points=[[a.x,a.y-a.h/2],[a.x,a.y-a.h/2-32],[x,a.y-a.h/2-32],[x,a.y],[a.x+a.w/2+2,a.y]].join(" ");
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
      edge.points=[start,...(proof?[[a.x,start[1]-21],[x,start[1]-21]]:[[x,start[1]]]),[x,end[1]],end].join(" ");
    }else{
      const [x1,y1]=port(a,b.x-a.x,b.y-a.y),[x2,y2]=port(b,a.x-b.x,a.y-b.y);
      edge.segment={x1,y1,x2,y2};
      x=(x1+x2)/2;
      y=(y1+y2)/2;
      dx=x2-x1;
      dy=y2-y1;
    }
    if(skip) y+=26;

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
    edge.labelX=x;
    edge.labelY=y+4;
  }
  return {nodes,edges,proof};
}
