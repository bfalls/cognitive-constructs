// Optional headless-browser evaluation, separate from the viewer and Python service.
const {chromium} = require("playwright-core");
const {spawn, execFileSync} = require("node:child_process");
const {once} = require("node:events");
const {performance} = require("node:perf_hooks");

function rss(pid) {
  return Number(execFileSync("ps",["-o","rss=","-p",String(pid)],{encoding:"utf8"})) / 1024;
}

async function measure(file) {
  const started = performance.now();
  const caps = file.includes("real") ? ["--hops","3"] : process.env.TIGHT === "1" ? ["--edges","4","--nodes","5","--page","3"] : [];
  const server = spawn("python3",["-B","-m","experiments.inspector.service",file,"--port","0",...caps],
                       {stdio:["ignore","pipe","inherit"]});
  let browser;
  try {
    const [line] = await once(server.stdout, "data");
    const ready = performance.now();
    browser = await chromium.launch({executablePath:process.env.CHROME, headless:true});
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror",e=>errors.push(e.message));
    page.setDefaultTimeout(5000);
    const cdp = await page.context().newCDPSession(page);
    const browserSession = await browser.newBrowserCDPSession();
    async function memory(){
      await cdp.send("HeapProfiler.collectGarbage");
      const heap=(await cdp.send("Runtime.getHeapUsage")).usedSize / 1048576;
      const {processInfo}=await browserSession.send("SystemInfo.getProcessInfo");
      const renderers=processInfo.filter(p=>p.type==="renderer");
      const {documents,nodes,jsEventListeners}=await cdp.send("Memory.getDOMCounters");
      return {documents,nodes,jsEventListeners,heap, rendererMiB:renderers.reduce((a,p)=>a+rss(p.id),0), serverMiB:rss(server.pid)};
    }
    await page.goto(line.toString().trim());
    await page.waitForSelector("#hits button");
    const initial = performance.now();
    const batches=Number(process.env.BATCHES || 1);
    if(!Number.isInteger(batches) || batches<1 || batches>20) throw Error("Use 1–20 batches");
    let warm, previous;
    async function sample(batch){
      const counts=await memory();
      warm ??= counts;
      // Chromium counts native transient nodes too. Check for sustained
      // retention over consecutive windows, and exact document/listener bounds.
      if(counts.documents>warm.documents || counts.jsEventListeners>warm.jsEventListeners ||
         (counts.nodes>warm.nodes && previous.nodes>warm.nodes && counts.nodes>previous.nodes))
        throw Error("retained DOM or listener growth at batch "+batch+" "+JSON.stringify({warm,counts}));
      previous=counts;
      return counts;
    }
    if (file.includes("real")) {
      await page.click("#hits button");
      await page.selectOption("#tab","compare");
      await page.waitForSelector(".pair article");
      await page.waitForFunction(()=>document.querySelector("#review").textContent.includes("unresolved"));
      await page.waitForFunction(()=>[...document.querySelectorAll(".pair>div")].every(x=>x.querySelector("article")));
      await page.waitForFunction(()=>!jobs.size);
      if(!await page.locator("#world .focus.warn").count() || await page.locator(".relation").count())
        throw Error("unresolved property display");

      if(process.env.SHOTS) await page.screenshot({path:process.env.SHOTS+"/comparison.png"});
      await page.fill("#q","BFO_0000040");
      await page.click("#find button");
      await page.click("#hits button");
      await page.waitForFunction(()=>!jobs.size && state.root.endsWith("BFO_0000040"));
      await page.setViewportSize({width:1680,height:1060});
      async function capture(mode){
        await page.waitForFunction(()=>!jobs.size);
        if(await page.textContent("#message")) throw Error(await page.textContent("#message"));
        if(process.env.SHOTS) await page.screenshot({path:process.env.SHOTS+"/"+mode+".png"});
      }
      await capture("radial");
      await page.uncheck("#derivedFilter");
      if(await page.locator(".derived:visible").count()) throw Error("derived toggle");
      await page.check("#derivedFilter");
      await page.selectOption("#layout","hierarchical");
      await page.fill("#hops","2");
      await page.click("#expand");
      await capture("hierarchical");
      await page.evaluate(()=>el("hops").value=3);
      await page.click('[aria-label="Explain material entity → entity"] text');
      await page.waitForSelector("#proof article");
      await capture("justification");
      if(await page.locator(".rule").count()!==4 || await page.locator(".reported").count()!==3)
        throw Error("missing material entity dependencies");
      if(batches>1){
        for(let batch=1;batch<=batches;batch++){
          await page.evaluate(async()=>{
            const conclusion=el("target").value;
            for(let i=0;i<100;i++){
              el("layout").value=i%2?"justification":"hierarchical";
              await graph("",i%2?conclusion:"");
              if(jobs.size || el("message").textContent || el("world").querySelectorAll(".rule").length!==(i%2?4:0))
                throw Error("incomplete proof switch");
            }
          });
          console.log(JSON.stringify({file,batch,proof:await sample(batch)}));
        }
      }
      await page.focus("#world .rule");
      await page.keyboard.press("Enter");
      await page.click("#proof button");
      await page.waitForFunction(()=>!jobs.size && el("tab").value==="evidence" &&
        el("layout").value==="radial" && el("records").querySelector("article"));
      await page.evaluate(()=>{
        select(OBO+"BFO_0000040");
        el("layout").value="justification";
        return graph("",OBO+"BFO_0000001");
      });
      await page.waitForFunction(()=>!jobs.size && el("proof").querySelector("article"));
      await page.fill("#hops","1");
      await page.click("#expand");
      await page.waitForFunction(()=>!jobs.size && el("coverage").textContent.includes("hop limit"));
      await page.selectOption("#layout","radial");
      await page.selectOption("#mode","derived");
      await page.waitForSelector(".derived line",{state:"attached"});
      await page.selectOption("#tab","grounds");
      await page.waitForSelector("#records article");
      await page.click("#plus");
      await page.click("#map g[role]:nth-last-child(1) rect");
      await page.waitForSelector("#world rect");
      await page.selectOption("#src","ro");
      await page.waitForSelector("#records strong");
      await page.waitForFunction(()=>!jobs.size);
      await page.evaluate(async()=>{
        select(OBO+"BFO_0000040");
        while(jobs.size) await new Promise(resolve=>setTimeout(resolve,1));
        if(!el("records").textContent.includes("ro ·") || !el("world").querySelector("rect"))
          throw Error("RO material entity");
        if(!el("world").querySelector(".derived")) throw Error("missing RO deduction");
        const world=el("world");
        const nodes=["root","second","third"].map(id=>({id,label:("long ontology label "+id+" ").repeat(5)}));
        const edges=[["root","second"],["root","third"],["second","root"]]
          .map(([child,parent])=>({child,parent,mode:"direct"}));
        el("layout").value="hierarchical";
        draw({nodes,edges});
        const boxes=[...world.querySelectorAll("rect")].map(r=>r.getBoundingClientRect());
        if(world.querySelectorAll(".relation").length!==3 || boxes.length!==3 ||
           [...world.querySelectorAll("g[role] text")].some(t=>t.getComputedTextLength()>+t.parentNode.querySelector("rect").getAttribute("width")) ||
           boxes.some((a,i)=>boxes.slice(i+1).some(b=>a.left<b.right && a.right>b.left && a.top<b.bottom && a.bottom>b.top)))
          throw Error("cycle, shared child or wrapping failure");
      });
      console.log("paired review, warrant view, graph and release navigation",errors);
    } else {
      await page.evaluate(async()=>{el("q").value="root"; await search();});
      await page.selectOption("#side","children");
      await page.click("#hits button");
      await page.waitForFunction(()=>!jobs.size);
      if(!await page.locator("#world line").count()){
        throw Error(await page.evaluate(()=>[el("key").textContent,el("message").textContent,
                    el("coverage").textContent,el("src").value].join(" ")));
      }
      await page.selectOption("#tab","evidence");
      await page.waitForFunction(()=>!jobs.size);
      for(let batch=1;batch<=batches;batch++){
        const before = await memory();
        const series = await page.evaluate(async()=>{
          const result={search:[], expand:[]};
          const limits=(await (await fetch("/api?op=sources")).json()).limits;
          for(let i=0;i<100;i++){
            const started=performance.now();
            document.getElementById("q").value="Item n";
            await search();
            result.search.push(performance.now()-started);
            const t=performance.now();
            select(i%2?"root":"n"+String(i).padStart(9,"0"));
            while(jobs.size) await new Promise(resolve=>setTimeout(resolve,1));
            result.expand.push(performance.now()-t);
            if(el("world").childElementCount>limits.nodes+limits.edges || el("hits").childElementCount>limits.page ||
               el("records").querySelectorAll("article").length>limits.page || el("message").textContent)
              throw Error("bounds or incomplete request");
          }
          if(!el("coverage").textContent.includes("truncated") || el("next").disabled)
            throw Error("missing overflow marker");
          return result;
        });
        const after=await sample(batch);
        const pct = a=>[.5,.95,.99].map(p=>a.sort((a,b)=>a-b)[Math.ceil(p*a.length)-1]);
        console.log(JSON.stringify({file,batch,version:browser.version(),ready:ready-started,
          first:initial-ready,before,after,search:pct(series.search),expand:pct(series.expand)}));
      }
      const firstWindow = await page.locator("#world g[role]").allTextContents();
      await page.click("#next");
      await page.waitForFunction(()=>!jobs.size);
      const secondWindow = await page.locator("#world g[role]").allTextContents();
      if(firstWindow.length!==secondWindow.length || firstWindow[1]===secondWindow[1])
        throw Error("window did not advance");
      await page.click("#more");
      await page.waitForFunction(()=>!jobs.size);
      await page.evaluate(async()=>{
        for(let i=0;i<10;i++) select("root");
        select("n000000003");
        while(jobs.size) await new Promise(r=>setTimeout(r,1));
        if(el("key").textContent!=="n000000003" || el("world").childElementCount!==1)
          throw Error("stale navigation");
      });
    }
    if(errors.length)throw Error(errors.join(","));
  } finally {
    if(browser) await browser.close();
    server.kill();
  }
}
(async()=>{for(const file of process.argv.slice(2))await measure(file);})()
  .catch(error=>{console.error(error);process.exitCode=1;});
