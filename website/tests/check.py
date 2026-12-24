"""Checks every page: overflow, console errors, broken links, headings, labels, menus, overlay, forms. Run: python tests/check.py [pages|flows|all] [screenshot folder]"""
import asyncio, sys, pathlib, threading, functools, http.server
from urllib.parse import urljoin, urlparse
from playwright.async_api import async_playwright
PUB=pathlib.Path(__file__).parents[1]/"public"; MODE=sys.argv[1] if len(sys.argv)>1 else "all"; SHOT=sys.argv[2] if len(sys.argv)>2 else None
SHOTS=("index.html","services/blister-packs.html","services/publicly-funded-vaccines.html","resources/index.html","refill.html","services/index.html","about.html","services/medical-supplies.html","contact.html","careers.html")
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
class Srv(http.server.ThreadingHTTPServer): request_queue_size=128
srv=Srv(("127.0.0.1",0),functools.partial(H,directory=str(PUB))); threading.Thread(target=srv.serve_forever,daemon=True).start()
B=f"http://127.0.0.1:{srv.server_port}/"; pages=[p.relative_to(PUB).as_posix() for p in PUB.rglob("*.html")]; bad=[]; links=set()
JS='''()=>{const w=document.documentElement.clientWidth;return{over:document.documentElement.scrollWidth-w,h1:document.querySelectorAll('h1').length,links:[...document.querySelectorAll('a[href]')].map(a=>a.href),nolab:[...document.querySelectorAll('input:not([type=hidden]),select,textarea')].filter(i=>!i.labels.length).length,dup:[...document.querySelectorAll('[id]')].map(e=>e.id).filter((v,i,a)=>a.indexOf(v)!=i),phone:[...document.querySelectorAll('.util .end')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.right<=w}).length,small:[...document.querySelectorAll('main .btn,main button')].filter(b=>b.offsetHeight&&b.offsetHeight<44).length,ghost:[...document.querySelectorAll('.btn')].filter(b=>{if(b.closest('.band'))return false;const s=getComputedStyle(b);return s.color=='rgb(255, 255, 255)'&&s.backgroundColor=='rgba(0, 0, 0, 0)'}).length,wide:[...document.querySelectorAll('main *')].filter(e=>!e.closest('svg,.hp')&&!e.matches('svg')&&e.getBoundingClientRect().right>w+1).slice(0,3).map(e=>e.tagName+'.'+e.className)}}'''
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
    await g.goto(B,wait_until="domcontentloaded"); await g.click(".drop>button"); ok("services menu opens",await g.is_visible(".mega"))
    if SHOT: await g.screenshot(path=f"{SHOT}/menu.png")
    await g.keyboard.press("Escape"); ok("Escape closes menu",not await g.is_visible(".mega"))
    await g.click(".helpb"); ok("help overlay opens",await g.is_visible("dialog.help"))
    if SHOT: await g.screenshot(path=f"{SHOT}/help.png")
    await g.keyboard.press("Escape"); ok("Escape closes help",not await g.is_visible("dialog.help"))
    await g.click('.tabs [data-c=vaccines]'); ok("filter shows 4 vaccines",await g.locator(".svc a:visible").count()==4)
    await g.goto(B+"book.html?for=travel-health"); ok("topic is preselected",await g.input_value("#topic")=="travel-health")
    await g.fill("#name","Test"); await g.fill("#phone","604"); await g.check("[name=consent]"); await g.click("[type=submit]"); ok("form is honest that nothing was sent","nothing was sent" in await g.inner_text(".result"))
    await g.goto(B+"refill.html"); await g.click("[type=submit]"); ok("empty form is blocked",await g.evaluate("!document.querySelector('form').checkValidity()&&!document.querySelector('.result').textContent"))
    await g.set_viewport_size({"width":390,"height":844}); await g.goto(B,wait_until="domcontentloaded"); await g.click(".burger"); await g.click(".drop>button"); ok("phone menu opens",await g.is_visible(".mega li a"))
    if SHOT: await g.screenshot(path=f"{SHOT}/menu-phone.png")
    for x in out: print("PASS" if x[1] else "FAIL",x[0])
async def main():
    async with async_playwright() as pw:
        br=await pw.chromium.launch(channel="chrome"); sem=asyncio.Semaphore(4); ctx=await br.new_context(); await ctx.route("**/fonts.g*/**",fonts)
        if MODE!="pages": await flows(br)
        if MODE!="flows": await asyncio.gather(*[one(ctx,sem,p) for p in pages])
        await br.close()
    n=0
    for l in links:
        u=urlparse(l)
        if u.netloc==urlparse(B).netloc:
            n+=1; f=PUB/(u.path.lstrip("/") or "index.html")
            if not f.is_file(): bad.append(("broken link",l))
    MODE!="flows" and print(len(pages),"pages x 3 sizes,",n,"internal links"); [print("PROBLEM",b) for b in bad]; print("ALL PASS" if not bad else f"{len(bad)} problems"); sys.exit(bool(bad))
asyncio.run(main())
