"""Checks every page: overflow, console errors, broken links, headings, labels, menus, overlay, forms. Run: python tests/check.py [pages|flows|all] [screenshot folder]"""
import asyncio, os, subprocess, tempfile, sys, pathlib, threading, functools, http.server
from urllib.parse import urljoin, urlparse
from playwright.async_api import async_playwright
PUB=pathlib.Path(__file__).parents[1]/"public"; MODE=sys.argv[1] if len(sys.argv)>1 else "all"; SHOT=sys.argv[2] if len(sys.argv)>2 else None
SHOTS=("index.html","services/blister-packs.html","services/publicly-funded-vaccines.html","resources/index.html","refill.html","services/index.html","vaccinations.html","services/over-the-counter-products.html","resources/safe-medication-storage.html","transfer.html","about.html","services/medical-supplies.html","contact.html","careers.html")
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
    def send_error(s,code,*a,**k):  # like the live host: 404.html at any depth
        f=pathlib.Path(s.directory)/"404.html"
        if code!=404 or not f.is_file(): return super().send_error(code,*a,**k)
        d=f.read_bytes(); s.send_response(404); s.send_header("Content-Type","text/html"); s.send_header("Content-Length",str(len(d))); s.end_headers(); s.wfile.write(d)
class Srv(http.server.ThreadingHTTPServer):
    request_queue_size=128
    def handle_error(s,*a):  # the browser dropping a download early is normal
        if not isinstance(sys.exc_info()[1],ConnectionError): super().handle_error(*a)
def serve(d):
    s=Srv(("127.0.0.1",0),functools.partial(H,directory=str(d))); threading.Thread(target=s.serve_forever,daemon=True).start(); return s
srv=serve(PUB)
B=f"http://127.0.0.1:{srv.server_port}/"; pages=[p.relative_to(PUB).as_posix() for p in PUB.rglob("*.html")]; bad=[]; links=set()
JS='''()=>{const w=document.documentElement.clientWidth;return{over:document.documentElement.scrollWidth-w,h1:document.querySelectorAll('h1').length,links:[...document.querySelectorAll('a[href]')].map(a=>a.href),nolab:[...document.querySelectorAll('input:not([type=hidden]),select,textarea')].filter(i=>!i.labels.length).length,dup:[...document.querySelectorAll('[id]')].map(e=>e.id).filter((v,i,a)=>a.indexOf(v)!=i),phone:+[...document.querySelectorAll('.head a[href^="tel"],.bar a[href^="tel"]')].some(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.right<=w+1}),small:[...document.querySelectorAll('a,button,summary,select,input:not([type=checkbox],[type=hidden])')].filter(b=>{if(b.closest('p,small,.hp,.skip,label')&&!b.matches('.more,.btn'))return false;const r=b.getBoundingClientRect();return r.width>1&&r.height>0&&r.height<43.5}).map(b=>b.textContent.trim().slice(0,30)),ghost:[...document.querySelectorAll('.btn')].filter(b=>{if(b.closest('.band'))return false;const s=getComputedStyle(b);return s.color=='rgb(255, 255, 255)'&&s.backgroundColor=='rgba(0, 0, 0, 0)'}).length,wide:[...document.querySelectorAll('main *')].filter(e=>!e.closest('svg,.hp')&&!e.matches('svg')&&e.getBoundingClientRect().right>w+1).slice(0,3).map(e=>e.tagName+'.'+e.className)}}'''
FC={}
async def fonts(route):
    u=route.request.url
    if u not in FC: FC[u]=asyncio.ensure_future(route.fetch())
    x=await FC[u]; await route.fulfill(response=x)
async def one(ctx,sem,p):
    async with sem:
        g=await ctx.new_page(); g.set_default_timeout(20000)
        g.on("console",lambda m:m.type=="error" and bad.append((p,"console",m.text))); g.on("pageerror",lambda x:bad.append((p,"js",str(x))))
        await g.goto(B+p,wait_until="domcontentloaded"); await g.evaluate("Promise.race([document.fonts.ready,new Promise(r=>setTimeout(r,4000))])")
        broken=await g.evaluate("""async()=>{const q=[...document.images];q.forEach(i=>i.loading='eager');await Promise.all(q.map(i=>i.decode().catch(()=>{})));return q.filter(i=>!i.naturalWidth).map(i=>i.src)}""")
        if broken: bad.append((p,"broken images",broken))
        for w in(390,768,1440):
            await g.set_viewport_size({"width":w,"height":900}); d=await g.evaluate(JS)
            if d["over"]>0 or d["wide"]: bad.append((p,w,"overflow",d["over"],d["wide"]))
            if d["h1"]!=1 or d["phone"]!=1 or d["nolab"] or d["dup"] or d["small"] or d["ghost"]: bad.append((p,w,"markup",d["h1"],d["nolab"],d["dup"],d["small"],d["ghost"]))
            links.update(d["links"])
            if SHOT and p in SHOTS and w!=768: await g.screenshot(path=f"{SHOT}/{p.replace('/','_')[:-5]}-{w}.png",full_page=True)
        await g.close()
async def flows(br):
    g=await br.new_page(viewport={"width":1366,"height":900}); g.set_default_timeout(15000); out=[]
    ok=lambda n,v:(out.append((n,bool(v))),v or bad.append(("flow",n)))
    await g.goto(B,wait_until="domcontentloaded"); ok("menu has all eleven pages",await g.locator(".row>*").count()==11); await g.click(".drop>button"); ok("services menu opens",await g.is_visible(".mega"))
    if SHOT: await g.screenshot(path=f"{SHOT}/menu.png")
    await g.keyboard.press("Escape"); ok("Escape closes menu",not await g.is_visible(".mega"))
    await g.click(".helpb:visible"); ok("help overlay opens",await g.is_visible("dialog.help"))
    if SHOT: await g.screenshot(path=f"{SHOT}/help.png")
    await g.keyboard.press("Escape"); ok("Escape closes help",not await g.is_visible("dialog.help"))
    await g.wait_for_selector(".film.on"); V="document.querySelector('.film video')"; ok("hero film plays silently on a loop",await g.evaluate(f"!{V}.paused&&{V}.loop&&{V}.muted"))
    near=await g.evaluate("async()=>{const v=document.querySelector('.film video');v.src=URL.createObjectURL(await (await fetch(v.src)).blob());await v.play();v.currentTime=v.duration-.5;await new Promise(r=>v.addEventListener('seeked',r,{once:true}));return v.duration-v.currentTime<1}")
    await g.wait_for_timeout(1300); ok("film restarts by itself",near and await g.evaluate(f"!{V}.paused&&{V}.currentTime<3"))
    ok("no button on the film",await g.locator(".film button").count()==0)
    await g.locator(".svc.six").scroll_into_view_if_needed(); await g.wait_for_selector(".svc.six .live.go .mv img"); await g.wait_for_timeout(1500)
    M="getComputedStyle(document.querySelector('.svc.six .mv')).transform"; m1=await g.evaluate(M); await g.wait_for_timeout(1700); ok("drawings move",m1!=await g.evaluate(M))
    await g.evaluate("scrollTo(0,0)"); R="(()=>{const c=document.querySelector('.hero .flow'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let h=0;for(let i=3;i<d.length;i+=4)h=(h*31+d[i])|0;return h})()"
    await g.wait_for_timeout(300); w1=await g.evaluate(R); await g.wait_for_timeout(500); ok("river lines flow",w1!=await g.evaluate(R))
    for sec,name in ((".people","community section waves flow"),(".cta","call section lines flow")):
        await g.locator(sec).scroll_into_view_if_needed(); Q=R.replace(".hero",sec); await g.wait_for_timeout(300); w1=await g.evaluate(Q); await g.wait_for_timeout(500); ok(name,w1!=await g.evaluate(Q))
    await g.evaluate("scrollTo(0,0)")
    await g.click(".motion"); await g.evaluate("scrollTo(0,0)"); await g.wait_for_timeout(300); w1=await g.evaluate(R); await g.wait_for_timeout(500); ok("footer button stills the river",w1==await g.evaluate(R)); await g.locator(".svc.six").scroll_into_view_if_needed(); await g.wait_for_timeout(300); m1=await g.evaluate(M); await g.wait_for_timeout(1700); ok("footer button pauses film and drawings",await g.evaluate(f"{V}.paused") and m1==await g.evaluate(M))
    await g.reload(wait_until="load"); ok("the choice is remembered",await g.inner_text(".motion")=="Play animations" and await g.evaluate(f"{V}.paused")); await g.click(".motion")
    c=await br.new_context(reduced_motion="reduce"); q=await c.new_page(); await q.goto(B,wait_until="load"); ok("no film for people who turn off motion",await q.evaluate(f"!{V}.src&&!!document.querySelector('.film img').naturalWidth")); ok("no moving river either",await q.evaluate("!document.querySelector('.flow')")); ok("no moving drawings either",await q.evaluate("!document.querySelector('.mv')&&document.querySelector('.motion').hidden")); await c.close()
    ok("home shows six services",await g.locator(".svc a:visible").count()==6)
    for p in("refill","transfer","book","contact"):
        await g.goto(B+p+".html",wait_until="domcontentloaded"); ok(p+": no dead form, call button instead",await g.locator("form").count()==0 and await g.locator(".main a.btn[href^='tel:+1604']").count()==1)
    await g.goto(B+"services/deep/nope.html",wait_until="load"); await g.wait_for_url("**/404.html"); ok("wrong deep address gets a styled page",await g.evaluate("getComputedStyle(document.body).backgroundColor")=="rgb(251, 247, 238)")
    # The online forms, in a throwaway copy with a pretend form service.
    tmp=tempfile.TemporaryDirectory(); subprocess.run([sys.executable,str(PUB.parent/"src/build.py")],env={**os.environ,"TEST_OUT":tmp.name,"TEST_FORM":"/send"},check=True,capture_output=True)
    sv=serve(tmp.name); F=f"http://127.0.0.1:{sv.server_port}/"; code=[500]; sent=[]
    async def take(r): sent.append(r.request.post_data or ""); await r.fulfill(status=code[0],body="{}")
    await g.route("**/send",take)
    await g.goto(F+"book.html?for=travel-health"); ok("topic is preselected",await g.input_value("#topic")=="travel-health")
    await g.fill("#name","Test"); await g.fill("#phone","604"); await g.check("[name=consent]"); await g.click("[type=submit]"); await g.wait_for_selector(".result.err"); ok("failed form says so","did not go through" in await g.inner_text(".result"))
    code[0]=200; await g.click("[type=submit]"); await g.wait_for_selector(".result:not(.err).msg"); ok("sent form confirms","We have your request" in await g.inner_text(".result") and len(sent)==2 and "travel-health" in sent[1])
    await g.goto(F+"refill.html"); await g.click("[type=submit]"); ok("empty form is blocked",await g.evaluate("!document.querySelector('form').checkValidity()&&!document.querySelector('.result').textContent") and len(sent)==2)
    await g.set_viewport_size({"width":390,"height":844}); await g.goto(B,wait_until="domcontentloaded"); await g.click(".burger"); await g.click(".drop>button"); ok("phone menu opens",await g.is_visible(".mega li a"))
    await g.goto(B,wait_until="domcontentloaded"); ok("phone bar has call, refill, help",await g.locator(".bar>*:visible").count()==3); await g.click(".bar .helpb"); ok("phone help opens",await g.is_visible("dialog.help"))
    if SHOT: await g.screenshot(path=f"{SHOT}/menu-phone.png")
    for x in out: print("PASS" if x[1] else "FAIL",x[0])
async def main():
    async with async_playwright() as pw:
        br=await pw.chromium.launch(channel="chrome"); sem=asyncio.Semaphore(4); ctx=await br.new_context(); await ctx.route("**/fonts.g*/**",fonts)
        if MODE!="pages": await flows(br)
        if MODE!="flows": await asyncio.gather(*[one(ctx,sem,p) for p in pages])
        try: await asyncio.wait_for(br.close(),10)  # every check is done by now; a busy computer can stall here
        except Exception as x: print('note: the test browser was slow to close',type(x).__name__)
    n=0
    for l in links:
        u=urlparse(l)
        if u.netloc==urlparse(B).netloc:
            n+=1; f=PUB/(u.path.lstrip("/") or "index.html")
            if not f.is_file(): bad.append(("broken link",l))
    MODE!="flows" and print(len(pages),"pages x 3 sizes,",n,"internal links"); [print("PROBLEM",b) for b in bad]; print("ALL PASS" if not bad else f"{len(bad)} problems"); sys.exit(bool(bad))
asyncio.run(main())
