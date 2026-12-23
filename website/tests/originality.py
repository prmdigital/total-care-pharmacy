"""Compares our wording with CityMed: reports any run of 7+ identical words. Stores none of their text."""
import re,pathlib,json
from playwright.sync_api import sync_playwright
PUB=pathlib.Path(__file__).parents[1]/"public"; U=["","pharmacy/","about-us/","contact/","book-an-appointment/"]+["services/"+x+"/" for x in "onsite-pharmacy free-delivery compounding-pharmacy free-blister-packs free-medication-reviews free-prescription-renewal blood-pressure-checks vaccinations-and-flu-shot smoking-cessation home-health-and-medical-equipment medication-disposal home-monitoring private-vaccination public-vaccination travel-vaccinations-consultation".split()]
W=lambda t:re.findall(r"[a-z0-9]+",t.lower().replace("’","").replace("'",""))
G=lambda w,n:{" ".join(w[i:i+n]) for i in range(len(w)-n+1)}
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome"); g=b.new_page(); g.set_default_timeout(40000); g.goto("https://citymedhealth.ca/robots.txt",wait_until="domcontentloaded")
    T=g.evaluate("""async U=>{const o={};const q=[...U];await Promise.all([1,2,3,4].map(async()=>{while(q.length){const u=q.shift();const r=await fetch('/'+u);const d=new DOMParser().parseFromString(await r.text(),'text/html');d.querySelectorAll('script,style,noscript').forEach(e=>e.remove());o[u]=r.status==200?d.body.textContent:''}}));return o}""",U)
    ours={f.relative_to(PUB).as_posix():re.sub(r"<[^>]+>"," ",re.sub(r"(?s)<(script|style|svg|head).*?</\1>"," ",f.read_text(encoding="utf8"))) for f in PUB.rglob("*.html")}; b.close()
their=set().union(*[G(W(t),7) for t in T.values()]); print("pages compared:",sum(bool(t) for t in T.values()),"of",len(U),"| words on our site:",sum(len(W(t)) for t in ours.values()))
hit=set()
for f,t in ours.items(): hit|=G(W(t),7)&their
print("shared 7-word runs:",len(hit)); [print("  ",h) for h in sorted(hit)[:20]]
