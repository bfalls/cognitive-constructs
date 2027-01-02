// Optional local integration workload against the same files as the launch shortcuts.
const assert = require("node:assert/strict");
const {chromium} = require("playwright-core");
const {spawn, execFileSync} = require("node:child_process");
const {once} = require("node:events");

async function exercise() {
  const server = spawn("python3",["-B","-m","experiments.inspector.service",".e007/real-validated.sqlite","--port","0"],
    {stdio:["ignore","pipe","inherit"]});
  let browser;
  try {
    const [line] = await once(server.stdout,"data");
    const url = line.toString().trim();
    browser = await chromium.launch({executablePath:process.env.CHROME});
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", e=>errors.push(e.message));
    page.setDefaultTimeout(6000);
    await page.goto(url);
    await page.waitForSelector("#hits button");
    const click = selector=>page.click(selector);
    const tab = name=>click('[data-view="'+name+'"]');
    const output = async expected=>{
      await page.waitForFunction(word=>document.querySelector("#answer").innerText.includes(word)
        || document.querySelector("#feedback").textContent && !document.querySelector("#feedback").textContent.includes("…"),expected);
      const text = await page.innerText("#answer");
      assert(text.includes(expected),expected+" · "+(await page.innerText("#feedback"))+" "+text.slice(0,200));
      return text;
    };
    async function command(text, expected) {
      await page.fill("#command",text);
      await page.press("#command","Enter");
      return output(expected);
    }
    await tab("search");
    await output("Matching subjects");
    await command("describe metre","base unit");
    await click("#answer button:has-text('Next page')");
    await page.waitForFunction(()=>document.querySelector("#answer").innerText.includes("Previous page"));
    await command("ontology metre","base unit");
    await command("describe centimetre","accepted");
    await page.click("#answer details:has(>svg) summary");
    await page.waitForSelector("#answer svg g");
    assert(await page.locator("#answer svg g").count()>1);
    await command("convert 100 cm to m","value 1");
    await tab("why");
    await output("evidence");
    await command("convert 1 mg to kg","1/1000000");
    await command("convert 1 ms to s","1/1000");
    await command("convert 1 m to s","withheld");
    await command("describe http://qudt.org/vocab/unit/IN","deferred");
    await command("search electron","subjects");
    await command("search electronXYZ1234","Unknown");
    await command("search property symbol","subjects");
    await command("convert 1 a to m","Ambiguous");
    await page.click("#answer button");
    await page.waitForFunction(()=>!document.querySelector("#answer").innerText.includes("Ambiguous")
      && document.querySelector("#answer").childElementCount>1);
    await command("events","Event 5");
    for (const event of ["1","2","5",""]) {
      await page.selectOption("#epoch",event);
      await output("Event 5");
      await command("convert 100 cm to m",event === "1" ? "withheld" : "accepted");
    }

    await tab("measure");
    await click("#demo");
    await page.waitForFunction(()=>document.querySelector("#unit").value==="m");
    const submit = async(mode,status)=>{
      await page.selectOption("#operation",mode);
      await click("#reports .primary");
      return output(status);
    };
    const answer = await submit("evaluate","123/1000");
    assert(answer.includes("supported"));
    await tab("why");
    await output("123/1000");
    await output("1/2000");
    await output("1/10000");
    await tab("measure");
    await submit("scale","accepted");
    await submit("compare","undetermined");
    await page.selectOption("#operation","difference");
    await click("#bind");
    await page.waitForFunction(()=>document.querySelector("#scopeCode").textContent.length===64);
    for (const [name,value] of Object.entries({scope:await page.textContent("#scopeCode"),basis:"synthetic linear case",
      covariance:"0",sensitivities:"1,-1",assumptions:"stipulated independent for demonstration"}))
      await page.fill('#model [name="'+name+'"]', value);
    await page.check("#model input[type=checkbox]");
    await submit("difference","1/3200000");

    const other = await browser.newPage();
    await other.goto(url);
    await other.click('[data-view="measure"]');
    await other.waitForSelector("#inputs input");
    assert.equal(await other.locator("#inputs input").first().inputValue(),"");
    await other.close();
    await click("#clear");
    assert.equal(await page.innerText("#answer"),"");
    assert.equal(await page.locator("#inputs input").first().inputValue(),"");
    const rejected = await page.evaluate(async()=>{
      const response = await fetch("/work",{method:"POST",
        headers:{"Content-Type":"application/json","X-Workbench":"1"},
        body:JSON.stringify({command:"search "+"a".repeat(2049)})});
      return [response.headers.get("Cache-Control"),!!(await response.json()).error];
    });
    assert.deepEqual(rejected,["no-store",true]);
    await command("sources","qudt");
    await command("rules","interpretations");
    await tab("coverage");
    await output("6572");
    // Return the old response last even if a transport ignores abort.
    await page.evaluate(()=>{
      const original = window.fetch;
      window.fetch = async (url,options)=>{
        if (!options?.body?.includes("search delayed")) return original(url,options);
        const result = await original(url,{...options,signal:undefined});
        await new Promise(done=>window.releaseLate=done);
        return result;
      };
    });
    await page.fill("#command","search delayed");
    await page.press("#command","Enter");
    await page.waitForFunction(()=>!!window.releaseLate);
    await command("describe metre","base unit");
    await page.evaluate(()=>window.releaseLate());
    await page.waitForTimeout(150);
    assert((await page.innerText("#answer")).includes("base unit"));
    const cdp = await page.context().newCDPSession(page);
    const sample = async()=>{
      await cdp.send("HeapProfiler.collectGarbage");
      const rss = Number(execFileSync("ps",["-o","rss=","-p",String(server.pid)]))/1024;
      const heap = (await cdp.send("Runtime.getHeapUsage")).usedSize/1048576;
      console.log({rss,heap,nodes:await page.locator("*").count()});
    };
    await sample();
    for (let i=0;i<30;i++) {
      await command("search electron","subjects");
    await command("search electronXYZ1234","Unknown");
    await command("search property symbol","subjects");
    await command("convert 1 a to m","Ambiguous");
    await page.click("#answer button");
    await page.waitForFunction(()=>!document.querySelector("#answer").innerText.includes("Ambiguous")
      && document.querySelector("#answer").childElementCount>1);
      await command("convert 1 mg to kg","1/1000000");
      await command("describe metre","base unit");
      if(i===9 || i===29) await sample();
    }
    assert.deepEqual(errors,[]);
    console.log("Browser checks passed");
  } finally {
    await browser?.close();
    server.kill();
  }
}
exercise().catch(e=>{console.error(e);process.exitCode=1;});
