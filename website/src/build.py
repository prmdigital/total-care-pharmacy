"""Builds the Total Care website into ../public. Run: python src/build.py"""
import json, os, pathlib, re, shutil
from html import escape as e
import config as C
from art import ic
from services import S, CATS
from pages import ARTS, HOMEFAQ
SRC=pathlib.Path(__file__).parent; OUT=pathlib.Path(os.environ.get("TEST_OUT",SRC.parent/"public")); A=OUT/"assets"; A.mkdir(parents=True,exist_ok=True)
C.FORM_ENDPOINT=os.environ.get("TEST_FORM",C.FORM_ENDPOINT); ON=bool(C.FORM_ENDPOINT)  # ON: online forms. Off: call-us panels.
(OUT/"services").mkdir(exist_ok=True); (OUT/"resources").mkdir(exist_ok=True)
for f in("site.css","site.js"): shutil.copy(SRC/f,A/f)
for f in (SRC/"brand").iterdir(): shutil.copy(f,A/f.name)  # logos and icons from the Total Care brand kit
(A/"illustrations").mkdir(exist_ok=True)
# The drawings keep their original colours in src. The brand guide colours are applied here, so they can change in one place.
TINT={"07213a":"011e39","407c85":"3f7b84","1c4026":"1a3f25","d56f2a":"d46e2b"}
GREEN,MIST,TEAL="cbd8c1","c0d2d7","a9c7cd"; CARDBG={"card-vaccine":GREEN,"card-travel":MIST,"card-renewal":TEAL,"card-blister":GREEN,"card-compound":TEAL,"card-ailment":MIST,"card-oat":MIST}  # behind each card drawing
DRAW=json.loads((SRC/"illustrations"/"live"/"live.json").read_text(encoding="utf8"))
for f in (SRC/"illustrations"/"live").glob("*.svg"):  # made by tools/layers.py
    k=next((k for k in CARDBG if f.stem.startswith(k)),None); tint={**TINT,DRAW[k]["bg"][1:]:CARDBG[k]} if k else TINT
    (A/"illustrations"/f.name).write_text(re.sub(r"#(\w{6})\b",lambda m:"#"+tint.get(m[1].lower(),m[1]),f.read_text(encoding="utf8")),encoding="utf8")
(A/"patterns").mkdir(exist_ok=True)
for f in (SRC/"patterns").glob("*.svg"): shutil.copy(f,A/"patterns"/f.name)
(A/"photos").mkdir(exist_ok=True)
(A/"video").mkdir(exist_ok=True)
for f in (SRC/"video").iterdir(): shutil.copy(f,A/"video"/f.name)
for f in (SRC/"photos").glob("*.jpg"):
    shutil.copy(f,A/"photos"/f.name); small=A/"photos"/f"{f.stem}-640.jpg"
    try:  # small copy for cards and phones
        from PIL import Image
        im=Image.open(f).convert("RGB"); im.resize((640,round(640*im.height/im.width)),Image.LANCZOS).save(small,quality=74,optimize=True,progressive=True)
    except ImportError:
        print("Pillow is not installed, so small photos are full size:",f.name); shutil.copy(f,small)
TEL="tel:+1"+re.sub(r"\D","",C.PHONE); CAT=dict(CATS); BY={s["slug"]:s for s in S}; PAGES=[]
NAV=[("index.html","Home"),("SERV","Services"),("vaccinations.html","Vaccinations"),("services/travel-health.html","Travel Health"),("services/compounding.html","Compounding"),("services/blister-packs.html","Blister Packaging"),("refill.html","Prescription Refills"),("transfer.html","Prescription Transfers"),("resources/index.html","Health Resources"),("about.html","About Us"),("contact.html","Contact")]
# Refills and transfers have their own pages, and are listed with the services.
TASKS=[dict(slug="prescription-refills",href="refill.html",cat="prescriptions",icon="pill",name="Prescription refills",short="Give us the number on your label and we will get it ready."),
 dict(slug="prescription-transfers",href="transfer.html",cat="prescriptions",icon="swap",name="Prescription transfers",short="We contact your previous pharmacy and arrange it for you.")]
ALL=TASKS+S; BY.update({s["slug"]:s for s in TASKS})
url=lambda s:s.get("href") or f'services/{s["slug"]}.html'
HIGH={"switching":1515,"neighbours":675}  # photos with their own height. All others are 1200 x 900.
PHOTOS=dict(listening="A pharmacist listening to an older man at a table in the pharmacy",walking="An older man carrying a pharmacy bag, walking with his daughter",doorstep="A delivery person handing a pharmacy bag to a woman at her door",neighbours="A pharmacist talking with people from the neighbourhood",switching="A pharmacist on the phone, checking a list of medicines",advice="A pharmacist showing a pill bottle to a customer",shelves="A pharmacist taking medicine from a shelf",pharmacist="A pharmacist reaching for a box on a shelf",choosing="Two people reading the label on a product",organizer="A weekly pill organizer",capsules="Orange and white capsules spilling from a bottle",monitor="A blood pressure cuff and monitor on an arm",vaccine="A bandage going on after a vaccine",mortar="Hands using a mortar and pestle",wheelchair="A woman walking with a man who is pushing a wheelchair",suitcase="Someone packing a suitcase",vancouver="Vancouver towers with mountains behind",
 delivery="A person handing over a parcel",consult="An older man talking with a health professional",ashtray="An ashtray full of cigarette ends",returns="Open pill bottles with tablets spilling out",vial="Gloved hands filling a syringe from a vial",flushot="A gloved hand giving a vaccine in the arm",glucose="Hands using a blood sugar meter",hands="Two people holding hands in support",phonecall="A woman smiling on a phone call",firstaid="An open first aid kit",planner="An open planner and a pen on a desk",reading="An open book, coffee and glasses",trail="A path through a green forest",river="A river winding through autumn trees in British Columbia",porch="A grandmother and her grandson on a porch",family="A family walking on a forest trail in autumn",gathering="A smiling group of people of all ages in front of a house",bottles="Medicine bottles in a row on a shelf",aisle="A pharmacist standing between tall shelves",clinic="A smiling health professional talking with a woman")
# The photo for each service, on its card and its page.
# Service photos. To add one, save it as src/photos/svc-<slug>.jpg (1200 x 900) and check its description here.
# A service without a photo file shows no photo, and its page and card close up.
SERVICE_PHOTOS={"prescription-refills":"A pharmacist handing a paper pharmacy bag to a woman",
 "prescription-transfers":"A pharmacist on the phone at a computer",
 "prescription-delivery":"A courier handing a pharmacy bag to an older man at his door",
 "blister-packs":"Hands holding a weekly blister pack",
 "prescription-renewals":"A pharmacist and a woman looking at a pill bottle",
 "medication-reviews":"A pharmacist going through medicine bottles with an older woman",
 "compounding":"A pharmacist mixing cream on a glass slab",
 "minor-ailments":"A pharmacist checking a rash on a man's forearm",
 "over-the-counter-products":"A pharmacist helping a father choose between two products",
 "blood-pressure-checks":"A pharmacist checking an older man's blood pressure",
 "quit-smoking":"A man breathing fresh air beside the sea",
 "home-monitoring":"A woman checking her blood pressure at her kitchen table",
 "medical-supplies":"A pharmacist adjusting a cane for an older man",
 "medication-return":"A hand dropping a medicine bottle into a collection bin",
 "flu-shots":"A pharmacist putting a bandage on a woman's arm",
 "routine-vaccinations":"A pharmacist talking with a mother and her adult daughter",
 "publicly-funded-vaccines":"An older couple laughing together after their vaccines",
 "private-vaccines":"Gloved hands holding a vaccine vial",
 "travel-health":"A pharmacist and a couple looking at a world map",
 "opioid-agonist-treatment":"A pharmacist and a man talking at a table"}
PHOTOS.update({f"svc-{k}":v for k,v in SERVICE_PHOTOS.items()})
LEAD={k:f"svc-{k}" for k in SERVICE_PHOTOS}
has=lambda n:(SRC/"photos"/f"{n}.jpg").exists()
def pic(n,cls="",lazy=True,sizes="(max-width:900px) 92vw, 600px",alt=True):
    if not n or n.startswith("svc-") and not has(n): return ""
    return f'<img class="{cls} photo" src="@/assets/photos/{n}.jpg" srcset="@/assets/photos/{n}-640.jpg 640w, @/assets/photos/{n}.jpg 1200w" sizes="{sizes}" width="1200" height="{HIGH.get(n,900)}" alt="{PHOTOS[n] if alt else ""}"{" loading=lazy" if lazy else ""}>'
def ill(n,cls="ill",lazy=True):  # decorative, the text beside it says the same
    # The whole drawing shows first. site.js swaps in the <template>, where the moving parts are separate pictures.
    m=LIVE[n]; w,h=m["w"],m["h"]; pic_=lambda f,x="": f'<img src="@/assets/illustrations/{f}.svg" width="{w}" height="{h}" alt=""{x}>'
    st=f"--w:{w};--h:{h}"+(f';--bg:#{CARDBG[n]};--f:{FOCUS[n]/w*100:.1f}%' if m["bg"] else "")+(f';--tall:{1/m["face"]:.2f}' if "face" in m else "")
    def lid(p,i): return f'<svg class="lid" style="--d:{2.2+i*1.7:.1f}s" viewBox="0 0 {w} {h}">'+"".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{p["skin"]}"/><path d="M{x-rx+2:.1f} {y}q{rx-2:.1f} {ry*.7:.1f} {2*rx-4:.1f} 0" fill="none" stroke="#24302c" stroke-width="{max(5,rx*.42):.1f}" stroke-linecap="round"/>' for x,y,rx,ry in p["eyes"])+'</svg>'
    parts="".join((f'<span class="mv {p["k"]}" style="--a:{p.get("deg",0)}deg;--s:{p.get("sec",5)}s;--o:{p["o"][0]}% {p["o"][1]}%">{pic_(f"{n}-{p["n"]}")}{lid(p,i) if "eyes" in p else ""}</span>' if "n" in p else lid(p,i)) for i,p in enumerate(m["parts"]))
    return f'<span class="live {cls}" style="{st}"><span class="cv">{pic_(n," loading=lazy" if lazy else "")}<template>{pic_(n+"-base")}{parts}</template></span></span>'
LIVE=DRAW
FOCUS={"card-vaccine":930,"card-travel":1900,"card-renewal":1060,"card-compound":1250,"card-blister":1250,"card-ailment":930,"card-oat":1100}  # what stays in view on phones
CARD=dict(sizes="(max-width:600px) 220px, 400px",alt=False)  # the card title already names it
def call(cls="btn",t=None): return f'<a class="{cls}" href="{TEL}">{ic("phone",20)}{t or "Call "+C.PHONE}</a>'
def page(path,title,desc,body,cta=True,schema=None):
    r="../" if "/" in path else ""; L=lambda p:r+p
    mega="".join(f'<div><b>{n}</b><ul>'+"".join(f'<li><a href="{L(url(s))}">{s["name"]}</a></li>' for s in ALL if s["cat"]==k)+(f'<li><a href="{L("services/index.html")}">See every service</a></li>' if k=="substance" else "")+"</ul></div>" for k,n in CATS)
    nav=""
    for h,n in NAV:
        if h=="SERV": nav+=f'<div class="drop"><button type="button" aria-expanded="false" aria-controls="mega">Services{ic("down",16)}</button><div class="mega" id="mega"><div class="wrap">{mega}</div></div></div>'
        else: nav+=f'<a href="{L(h)}"{" aria-current=page" if h==path else ""}>{n}</a>'
    canon=f'<link rel="canonical" href="{C.BASE_URL}/{path.replace("index.html","")}">' if C.BASE_URL else ""
    if C.PREVIEW or path=="404.html": canon+='<meta name="robots" content="noindex">'
    # The host shows 404.html at any depth, where relative links break, so send deep addresses to the real page.
    preview=f'<meta property="og:image" content="{C.BASE_URL}/assets/link-preview-1200x630.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">' if C.BASE_URL else ""
    if path=="404.html": canon+="<script>(()=>{const s=location.pathname.split('/'),r=location.hostname.endsWith('github.io')?2:1;if(location.protocol!='file:'&&s.length>r+1)location.replace(s.slice(0,r).join('/')+'/404.html')})()</script>"
    sch=f'<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script>' if schema else ""
    end=f'<section class="band cta"><div class="wrap duo{" plain" if path.startswith("services/") else ""}">{"" if path.startswith("services/") else pic("phonecall").replace("@/",r)}<div><h2>Questions about your medicine?</h2><p>Call us or come in. You do not need an appointment, and no question is too small.</p><div class="acts">{call("btn lt")}<a class="btn ol" href="{L("contact.html")}">Contact us</a></div></div></div></section>' if cta else '<div style="height:40px"></div>'
    html=f'''<!DOCTYPE html>
<html lang="en-CA"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}">{canon}
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta name="theme-color" content="#011e39">{preview}<link rel="icon" href="{L("assets/favicon.ico")}?v=2" sizes="48x48"><link rel="icon" href="{L("assets/favicon.svg")}?v=2" type="image/svg+xml"><link rel="apple-touch-icon" href="{L("assets/apple-touch-icon.png")}?v=2"><link rel="manifest" href="{L("assets/site.webmanifest")}?v=2">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" media="print" onload="this.media='all'" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&display=swap"><link rel="stylesheet" href="{L("assets/site.css")}">{sch}</head>
<body><a class="skip" href="#main">Skip to content</a>
<header class="head"><div class="wrap"><a class="logo" href="{L("index.html")}"><img src="{L("assets/logo-small.svg")}" width="266" height="64" alt="Total Care Pharmacy home"></a><button class="helpb hb" type="button" aria-haspopup="dialog">{ic("help",22)}Help</button><button class="burger" type="button" aria-expanded="false" aria-controls="nav">{ic("menu",22)}Menu</button></div><nav class="nav" id="nav" aria-label="Main"><div class="row">{nav}</div></nav></header>
<main id="main">{body.replace("@/",r)}{end}</main>
<footer><div class="wrap"><div><a class="flogo" href="{L("index.html")}"><img src="{L("assets/logo-small-white.svg")}" width="266" height="64" alt="Total Care Pharmacy home"></a><p class="land">Your neighbourhood pharmacy on East Hastings.</p></div>
<div><h2>Prescriptions and visits</h2><ul>{"".join(f'<li><a href="{L(h)}">{n}</a></li>' for h,n in [("refill.html","Prescription refills"),("transfer.html","Prescription transfers"),("book.html","Book a pharmacy service"),("vaccinations.html","Vaccinations"),("services/opioid-agonist-treatment.html","Opioid agonist treatment (OAT)"),("prescriptions.html","How prescriptions work")])}</ul></div>
<div><h2>Total Care</h2><ul>{"".join(f'<li><a href="{L(h)}">{n}</a></li>' for h,n in [("services/index.html","All services"),("resources/index.html","Health resources"),("about.html","About us"),("careers.html","Work with us"),("contact.html","Contact")])}</ul></div>
<div><h2>Visit, call or fax</h2><ul><li><a href="{C.MAP_URL}">{C.STREET}<br>{C.CITY}<br>{C.POSTAL}</a></li><li><a href="{TEL}">Phone {C.PHONE}</a></li><li class="say2">Fax {C.FAX}</li><li class="say2">{C.HOURS}</li></ul></div>
<div class="legal"><span>© 2026 {C.NAME}</span><a href="{L("privacy.html")}">Privacy</a><a href="{L("terms.html")}">Terms of use</a><button class="motion" type="button" hidden>Pause animations</button><span>In an emergency, call 9-1-1.</span></div></div></footer>
<div class="bar"><a href="{TEL}">{ic("phone",22)}Call us</a><a href="{L("refill.html")}">{ic("pill",22)}Refill</a><button class="helpb" type="button" aria-haspopup="dialog">{ic("help",22)}Help</button></div>
<dialog class="help" aria-labelledby="helpt"><header><div><h2 id="helpt">How can we help?</h2></div><button type="button" aria-label="Close">{ic("close",24)}</button></header>
<a href="{TEL}">{ic("phone",26)}<div><b>Call the pharmacy</b><span>{C.PHONE}</span></div></a><a href="{L("refill.html")}">{ic("pill",26)}<div><b>Refill a Prescription</b><span>Have your prescription number ready</span></div></a><a href="{L("transfer.html")}">{ic("swap",26)}<div><b>Transfer Your Prescription</b><span>We contact your previous pharmacy</span></div></a><a href="tel:988">{ic("heart",26)}<div><b>9-8-8 Suicide Crisis Helpline</b><span>Call or text, any time</span></div></a><a href="tel:811">{ic("chat",26)}<div><b>HealthLink BC nurse line</b><span>Dial 8-1-1, any time</span></div></a><a href="tel:911">{ic("plus",26)}<div><b>Emergency</b><span>Call 9-1-1</span></div></a></dialog>
<script src="{L("assets/site.js")}" type="module"></script></body></html>'''
    html=html.replace(' type="module"',' defer')
    (OUT/path).write_text(html,encoding="utf8"); PAGES.append(path)
def head(h1,lead,crumbs=(),art="reading",task=False,drawing=""):
    c="".join(f'<a href="@/{h}">{n}</a><span aria-hidden="true">/</span>' for h,n in [("index.html","Home"),*crumbs])
    shot=ill(drawing,"hill",False) if drawing else pic(art,"hpic",False)
    return f'<div class="phead{" task" if task else ""}{"" if shot else " plain"}"><div class="wrap"><div><nav class="crumb" aria-label="Breadcrumb">{c}<span aria-current="page">{h1 if len(h1)<44 else "This page"}</span></nav><h1>{h1}</h1><p class="lead">{lead}</p></div>{shot}</div></div>'
def faq(q,h="Questions people ask",art=""): return f'<section class="faq">'+(f'<div class="faqtop"><h2>{h}</h2>{ill(art)}</div>' if art else f'<h2>{h}</h2>')+"".join(f'<details><summary>{a}</summary><p>{b}</p></details>' for a,b in q)+'</section>'
DRAWN={"flu-shots":"vaccine","travel-health":"travel","compounding":"compound","blister-packs":"blister","prescription-refills":"renewal","minor-ailments":"ailment"}  # home page cards
def svc(items,cls=""): return f'<div class="svc {cls}">'+"".join(f'<a href="@/{url(s)}">{ill("card-"+DRAWN[s["slug"]],"") if cls=="six" else pic(LEAD[s["slug"]],**CARD)}<div><h3>{s["name"]}</h3><p>{s["short"]}</p></div></a>' for s in items)+'</div>'
def mini(items): return '<ul class="mini">'+"".join(f'<li><a href="@/{h}">{ic(i,24)}<b>{n}</b></a></li>' for h,i,n in items)+'</ul>'
def steps(x): return '<ol class="steps">'+"".join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a,b in x)+'</ol>'
# Drawn steps: the four pictures share one landscape, walking from the first call to the pharmacy bag.
def walk(x,pics): return '<ol class="walk">'+"".join(f'<li style="--i:{i}"><span class="scene">{ill(pics[i])}</span><div><h3>{a}</h3><p>{b}</p></div></li>' for i,(a,b) in enumerate(x))+'</ol>'
def grid(x): return '<div class="grid2">'+"".join(f'<div><h3>{a}</h3><p>{b}</p></div>' for a,b in x)+'</div>'
def ticks(x): return '<ul class="ticks">'+"".join(f'<li>{a}</li>' for a in x)+'</ul>'
def table(x): return '<table><tbody>'+"".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a,b in x)+'</tbody></table>'
def note(h,t): return f'<section class="note"><h2>{h}</h2><p>{t}</p></section>'
def block(k,h,x):
    if k=="note": return note(h,x)
    inner={"steps":steps,"grid":grid,"list":ticks,"table":table,"chips":lambda x:'<ul class="chips">'+"".join(f'<li>{a}</li>' for a in x)+'</ul>',"split":lambda x:'<div class="split">'+"".join(f'<div><h3>{a}</h3>{ticks(b)}</div>' for a,b in x)+'</div>'}[k](x)
    return f'<section><h2>{h}</h2>{inner}</section>'
def side(extra="",topic=""): return f'<aside class="side"><div class="card"><h3>Questions?</h3><p>{C.HOURS if C.HOURS.startswith("Call") else "Open "+C.HOURS}</p>{call()}<a class="btn alt" href="@/book.html{"?for="+topic if topic else ""}">Book a Pharmacy Service</a></div>{extra}</aside>'
def rel(items,h): return f'<nav class="card" aria-label="{h}"><h3>{h}</h3><ul>'+"".join(f'<li><a href="@/{url(s)}">{s["name"]}</a></li>' for s in items)+'</ul></nav>'
def layout(main,sd): return f'<div class="wrap page"><div class="main">{main}</div>{sd}</div>'
P=lambda *t:"".join(f"<p>{x}</p>" for x in t)

# Home
arts=lambda items:'<div class="arts">'+"".join(f'<a href="@/resources/{a["slug"]}.html">{pic(a["art"],**CARD)}<h3>{a["name"]}</h3><p>{a["short"]}</p></a>' for a in items)+'</div>'
# Services on the home page: the OAT card, six drawn cards, then other services as a short list.
SWITCH=walk([("Tell us who you are","Call, come in, or use the online form." if ON else "Phone us, or stop by the pharmacy and say hello."),("We make the switch","We contact your last pharmacy for you."),("We check your list","A pharmacist checks all your medicines."),("Pick up or delivery","Choose the one that works best for you.")],("call","switch","check","bag"))
OAT=f'''<div class="feature">{ill("card-oat","")}<div><h3>Opioid agonist treatment (OAT)</h3><p>Private, respectful care for people starting or continuing treatment with methadone, buprenorphine and other prescribed medicines.</p><div class="acts"><a class="btn" href="@/services/opioid-agonist-treatment.html">About OAT services</a></div></div></div>'''
# The health articles on the home page: hidden for now (HOME_ARTICLES in config.py). The article pages stay.
KNOW=f'''<section class="wrap sec"><div class="top"><h2>Health knowledge for everyday life</h2><a class="more" href="@/resources/index.html">All health resources {ic("arrow",20)}</a></div>{arts(ARTS[:6])}</section>''' if C.HOME_ARTICLES else ''
MAIN=("flu-shots","travel-health","prescription-refills","blister-packs","compounding","minor-ailments")
MORE=("routine-vaccinations","prescription-transfers","medication-reviews","over-the-counter-products")
page("index.html","Pharmacy on East Hastings, Vancouver | Total Care Pharmacy",f"Total Care Pharmacy at {C.STREET}, Vancouver. Refill or transfer a prescription, get a vaccine, or talk to a pharmacist. Call {C.PHONE}.",
f'''<section class="hero"><div class="wrap"><div class="say"><h1>Healthcare rooted in community</h1><p>Vaccinations, prescription support, compounding, blister packaging and everyday pharmacy care for people across urban and rural communities.</p><div class="acts"><a class="btn big" href="@/refill.html">{ic("pill",22)}Refill a Prescription</a><a class="btn big alt" href="@/transfer.html">Transfer Your Prescription</a></div></div><div class="film"><picture><source media="(max-width:1280px)" srcset="@/assets/video/hero-small.jpg"><img src="@/assets/video/hero.jpg" width="1080" height="864" alt="A pharmacist talking with a customer at the counter"></picture><video muted loop playsinline preload="none" aria-hidden="true" data-src="@/assets/video/hero.mp4" data-small="@/assets/video/hero-small.mp4"></video></div></div></section>
<section class="wrap sec duo intro">{pic("listening","arch")}<div><h2>Care that begins with listening</h2><p>Every patient brings a different health story. Our pharmacists take time to listen, explain your options clearly and help you choose the right next step.</p><ul class="ticks"><li>Clear explanations without confusing medical language</li><li>Private conversations when you need them</li><li>Support for individuals, families and caregivers</li><li>Help choosing everyday products off the shelf</li></ul><div class="acts"><a class="btn" href="@/about.html">About us</a></div></div></section>
<section class="tint"><div class="wrap sec"><div class="top"><h2>Services for everyday health</h2><a class="more" href="@/services/index.html">See all services {ic("arrow",20)}</a></div>{OAT}{svc([BY[k] for k in MAIN],"six")}{mini([(url(BY[k]),BY[k]["icon"],BY[k]["name"]) for k in MORE])}</div></section>
<section class="wrap sec change"><h2>A simpler way to change pharmacies</h2><p class="under">You do not need to manage it alone. It takes four short steps.</p>{SWITCH}<div class="acts"><a class="btn" href="@/transfer.html">Transfer Your Prescription</a></div></section>
<section class="band people"><div class="wrap sec duo"><div><h2>Connected to the communities we serve</h2><p>We welcome people from every background. Whether you live around the corner or travel in from out of town, our team makes pharmacy care easier to reach and easier to understand.</p><div class="acts"><a class="btn lt" href="{C.MAP_URL}">{ic("pin",20)}Get directions</a></div></div><div class="trio">{pic("neighbours")}{pic("doorstep")}{pic("walking")}</div></div></section>
{KNOW}
<div class="wrap" style="padding-bottom:clamp(64px,8vw,112px)">{faq(HOMEFAQ,art="ask")}</div>''',
schema={"@context":"https://schema.org","@type":"Pharmacy","name":C.NAME,"telephone":"+1-"+C.PHONE,"faxNumber":"+1-"+C.FAX,"address":{"@type":"PostalAddress","streetAddress":C.STREET,"addressLocality":"Vancouver","addressRegion":"BC","postalCode":C.POSTAL,"addressCountry":"CA"}})

# Services
page("services/index.html","Pharmacy services in Vancouver | Total Care Pharmacy","Flu shots, travel vaccinations, refills, transfers, blister packaging, compounding, opioid agonist treatment (OAT) and more at Total Care Pharmacy.",
 head("Services","Care for everyday health, for people from every background. If you do not see what you need, ask us.",art="")+'<div class="wrap" style="padding-bottom:50px">'+"".join(f'<section style="padding-top:52px"><h2 style="margin-bottom:22px">{n}</h2>{svc([s for s in ALL if s["cat"]==k])}</section>' for k,n in CATS)+'</div>')
for s in S:
    same=[x for x in S if x["cat"]==s["cat"] and x is not s] or [BY["quit-smoking"],BY["medication-reviews"],BY["prescription-delivery"]]
    page(f'services/{s["slug"]}.html',f'{s["name"]} | Total Care Pharmacy Vancouver',s["short"]+" Total Care Pharmacy, East Hastings, Vancouver.",
     head(s["h1"],s["lead"],[("services/index.html","Services"),*([("vaccinations.html","Vaccinations")] if s["cat"]=="vaccines" else [])],LEAD[s["slug"]]).replace('<span aria-current="page">'+s["h1"],'<span aria-current="page">'+s["name"])+layout(P(*s["intro"])+"".join(block(*b) for b in s["blocks"])+faq(s["faqs"]),side(rel(same,"Related services"),s["slug"])))

V=[s for s in S if s["cat"]=="vaccines"]
page("vaccinations.html","Vaccinations in Vancouver: flu, routine and travel | Total Care Pharmacy","Flu shots, routine vaccinations and travel vaccinations from a pharmacist at Total Care Pharmacy on East Hastings, Vancouver.",
 head("Vaccinations","Flu shots, routine vaccines and travel vaccines, with time to ask your questions first.",art="vaccine")+layout(
 P("You do not have to know which vaccine you need. Tell us your age, your plans and what you have had before, and a pharmacist will go through the choices with you.")+
 f'<section><h2>What are you looking for?</h2>{svc(V)}</section>'+
 block("steps","How a visit works",[("Call or come in","Tell us which vaccine you want, or ask us."),("We check first","We check your health and vaccine record."),("You get your shot","It is quick. Wear a sleeve that rolls up."),("Rest for 15 minutes","Stay near us in case you have a reaction.")])+
 block("list","What to bring",["your BC Services Card or Personal Health Number","any vaccine record you have","a list of your medicines and allergies","your travel dates and stops, if you are going away"])+
 block("note","Call ahead for a specific vaccine","We do not always have every vaccine in the store. A quick call saves you a trip.")+
 faq([("Do I need an appointment?","You can walk in and ask. Booking helps us have your vaccine ready and saves you a wait."),("Will I have to pay?","BC covers many vaccines. Most travel vaccines, and some others, are not covered. You will hear the price before you decide."),("What if I am not sure about a vaccine?","That is a good reason to talk. Ask us what it does, what the common side effects are and what happens if you wait.")]),
 side('<div class="card"><h3>Going away?</h3><p>Come at least six weeks before you leave, if you can.</p><a class="btn alt" href="@/services/travel-health.html">Travel vaccinations</a></div>')),)

page("prescriptions.html","Prescriptions, refills and transfers | Total Care Pharmacy","How to fill, refill or transfer a prescription at Total Care Pharmacy on East Hastings in Vancouver.",
 head("Prescriptions","New prescription, refill, or a transfer from another pharmacy. Here is how it works.",art="pharmacist")+layout(
 P("Your prescriber can send a prescription straight to us, or you can bring in the paper copy. Before you take anything new, a pharmacist will explain what it is for, how to take it, and what to watch out for.")+
 block("steps","Filling a prescription",[("Get it to us","Your prescriber sends it here, or you bring it in yourself."),("We check it","We look at your allergies, other medicines and coverage."),("We talk it over","You hear how to take it, and you can ask us any question."),("You choose","Pick it up at our counter, or ask our team about delivery.")])+
 block("split","Refill or renewal?",[("A refill",["your prescription has repeats left","give us the number on the label","call when you have about a week left"]),("A renewal",["no repeats are left","a pharmacist may be able to renew it","we contact your prescriber if we cannot"])])+
 block("note","Do not run out","If you are down to your last few doses, call us now. In many cases a pharmacist can give you enough to get by.")+
 f'<section><h2>Make it easier</h2>{svc([BY[k] for k in("prescription-delivery","blister-packs","prescription-renewals","medication-reviews")])}</section>'+
 faq([("What does it cost?","It depends on the medicine and your coverage. We check PharmaCare and private plans, and tell you the price before you pay."),("Can I ask for the generic?","Yes. Generics have the same active ingredient and usually cost less. We will tell you when there is one."),("Can someone pick up for me?","Yes, in most cases. Let us know who is coming. They may need to show ID.")]),
 f'<aside class="side"><div class="card"><h3>Ready to start?</h3><a class="btn" href="@/refill.html">Refill a Prescription</a><a class="btn alt" href="@/transfer.html">Transfer Your Prescription</a>{call("btn alt")}</div></aside>'))


page("about.html","About Us: Total Care Pharmacy | East Hastings, Vancouver","Who we are and how we care for people at Total Care Pharmacy on East Hastings in Vancouver.",
 head("About us","Community-rooted healthcare, for people from every background.",art="gathering")+layout(
 P("We are a community pharmacy built around respectful, practical and accessible healthcare. Our team supports people from every background with vaccinations, prescription refills, transfers, compounding, blister packaging, minor ailments support and everyday health products.","We believe good pharmacy care begins with listening. We take time to understand your needs, explain your options clearly and help you feel confident about your health decisions.")+
 '<section><h2>What guides us</h2><ul class="values">'+"".join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a,b in [("Care","We look after the person first, and the prescription second."),("Connection","We get to know you, your family and the people who help you."),("Respect","Your time, your culture and your choices matter at our counter."),("Belonging","Everyone who comes through our door has a place here.")])+'</ul></section>'+
 block("grid","What you can expect from us",[("We listen first","You know your body and your life. We start there."),("We speak plainly","No jargon. If we use a word you do not know, stop us."),("We respect your choices","Your family, your culture and your own remedies have a place in your care."),("We keep it private","What you tell us stays between us and your care team."),("We do not judge","Whatever brought you in, you are welcome."),("We own our mistakes","If we get something wrong, tell us, and we will work to make it right.")])+
 block("note","The eagle and the land","Our logo brings together an eagle, the mountains, cedars, a river and a mortar and pestle. This place, and caring for the people who live here, are at the centre of what we do.")+
 faq([("Who can use the pharmacy?","Everyone. We serve individuals and families from the city, from rural areas and from surrounding communities, as well as newcomers and travellers."),("How do I give feedback or make a complaint?","Ask for the pharmacy manager, by phone or in person. If you are not satisfied, you can contact the College of Pharmacists of BC, which regulates pharmacies."),("Can I bring family with me?","Always. Bring whoever helps you feel at ease.")]),
 side('<div class="card"><h3>Work with us</h3><p>Do you care about this community?</p><a class="btn alt" href="@/careers.html">See how to apply</a></div>')))

page("careers.html","Work with us | Total Care Pharmacy","Interested in working at Total Care Pharmacy on East Hastings in Vancouver? Here is how to get in touch.",
 head("Work with us","We look for kind, careful people who want to serve this community.",art="pharmacist")+layout(
 P("We would like to hear from pharmacists, pharmacy technicians, assistants, delivery drivers and students. People of every background are welcome to apply.")+
 block("list","What matters to us",["you treat every person at the counter with dignity","you double-check your work","you are willing to learn about the people we serve","you speak up when something is not right"])+
 block("steps","How to apply",[("Call or drop in","Ask for the manager, either by phone or at the counter."),("Bring your resume","Tell us the kind of work and the hours you are looking for."),("Come for a talk","We will show you around, and you can ask questions too.")]),side()))

# Forms
def field(n,l,t="text",req=True,full=False,hint="",extra=""):
    r=" required" if req else ""; opt="" if req else " (optional)"
    d=f' aria-describedby="{n}-h"' if hint else ""; h=f'<small id="{n}-h">{hint}</small>' if hint else ""
    c=f'<textarea id="{n}" name="{n}"{r}{d}></textarea>' if t=="area" else f'<input id="{n}" name="{n}" type="{t}"{r}{d} {extra}>'
    return f'<div class="{"full" if full else ""}"><label for="{n}">{l}{opt}</label>{c}{h}</div>'
def select(n,l,o,full=False): return f'<div class="{"full" if full else ""}"><label for="{n}">{l}</label><select id="{n}" name="{n}">'+"".join(f'<option value="{v}">{t}</option>' for v,t in o)+'</select></div>'
READY=dict(
 refill=("Refill by phone","Call us and we will start your refill while you are on the line.",["your name and date of birth","the prescription number on the label","whether you want pickup or delivery"]),
 transfer=("Transfer with one call","Call us and we will contact your previous pharmacy for you.",["your name and date of birth","the name of your current pharmacy, and its phone number if you know it","which medicines to transfer, or just say all of them"]),
 visit=("Call to book a visit","Tell us what you need and we will find a time together.",["what the visit is for","the days and times that suit you","anything that would make it easier, like a private space or a support person"]))
def callbox(kind):
    h,p,r=READY[kind]
    return f'<section class="callbox"><h2>{h}</h2><p>{p}</p>{call("btn big")}<h3>Have this ready</h3>{ticks(r)}</section>'
def form(kind,fields,btn):
    if not ON: return callbox(kind)
    return f'<form class="form" novalidate-off data-endpoint="{C.FORM_ENDPOINT}" data-phone="{C.PHONE}">'.replace(" novalidate-off","")+f'<input type="hidden" name="form" value="{kind}"><div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>{fields}<label class="chk full"><input type="checkbox" name="consent" required><span>You may contact me about this request. I have read the <a href="@/privacy.html">privacy page</a>.</span></label><div class="full"><button class="btn" type="submit">{btn}</button></div><p class="result" role="status" tabindex="-1"></p></form>'
who=field("name","Full name",extra='autocomplete="name"')+field("phone","Phone number","tel",extra='autocomplete="tel"')
urgent=note("Need it today?",f"Please call us at {C.PHONE}. We may not see an online request right away.") if ON else ""
visit=side() if ON else f'<aside class="side"><div class="card"><h3>Prefer to come in?</h3><p>{C.STREET}<br>{C.CITY}<br>{C.POSTAL}</p><p>{C.HOURS}</p><a class="btn alt" href="{C.MAP_URL}">Get directions</a></div></aside>'
page("refill.html","Refill a prescription | Total Care Pharmacy","Ask for a prescription refill at Total Care Pharmacy in Vancouver.",head("Refill a prescription","Have your bottle or blister pack label handy.",art="svc-prescription-refills",task=True)+layout(form("refill",who+field("dob","Date of birth","date",hint="So we find the right record.")+select("how","How would you like it?",[("pickup","Pick up"),("delivery","Delivery")])+field("rx","Prescription numbers","area",full=True,hint="The number is on the label. You can list more than one."),"Send refill request")+urgent,visit),cta=False)
page("transfer.html","Transfer your prescriptions | Total Care Pharmacy","Transfer your prescriptions to Total Care Pharmacy on East Hastings. We contact your previous pharmacy for you.",head("Transfer your prescriptions","You do not need to manage the process alone. We contact your previous pharmacy for you.",art="svc-prescription-transfers",task=True)+layout(form("transfer",who+field("dob","Date of birth","date")+field("oldphone","Your pharmacy’s phone number","tel",req=False)+field("old","Name of your current pharmacy",full=True)+field("meds","Which medicines?","area",req=False,full=True,hint="Leave this empty to transfer all of them."),"Ask for a transfer")+f'<section><h2>How a transfer works</h2>{SWITCH}</section>'+note("On opioid agonist treatment or another controlled medicine?",f"Please call us at {C.PHONE} instead, so we can plan the timing with you." if ON else "Please tell us when you call, so we can plan the timing with you.")+f'<p><a class="more" href="@/resources/transfer-your-prescriptions.html">What happens when you change pharmacies {ic("arrow",20)}</a></p>',visit),cta=False)
page("book.html","Book a pharmacy service | Total Care Pharmacy","Ask for a pharmacist visit at Total Care Pharmacy: vaccines, minor ailments, medication reviews and travel health.",head("Book a pharmacy service","Pick what you need and a time that suits you. We will call to confirm." if ON else "Vaccines, reviews, travel health or a quiet talk with a pharmacist.",art="planner",task=True)+layout(form("visit",who+select("topic","What is the visit for?",[(s["slug"],s["name"]) for s in S]+[("other","Something else")],True)+field("day","Preferred day","date",req=False)+select("time","Time of day",[("any","Any time"),("morning","Morning"),("afternoon","Afternoon")])+field("access","Anything that would make the visit easier?","area",req=False,full=True,hint="For example: a private space, a support person, or help with stairs. Please leave out medical details."),"Ask for this visit")+note("No appointment?","You can also walk in. A booked visit means less waiting."),visit),cta=False)
page("contact.html","Contact Total Care Pharmacy | East Hastings, Vancouver","Phone, location and contact form for Total Care Pharmacy on East Hastings Street in Vancouver.",head("Contact us","Call, come in, or send a message." if ON else "Call us or come in.",art="vancouver",task=True)+layout(
 f'<div class="split"><div><h3>Phone and fax</h3><p>{C.HOURS}</p>{call()}<p class="fax">Fax {C.FAX}</p></div><div><h3>Location</h3><p>{C.STREET}<br>{C.CITY}<br>{C.POSTAL}</p><p><a class="more" href="{C.MAP_URL}">Get directions {ic("arrow",20)}</a></p></div></div>'+('<section><h2>Send a message</h2>'+form("contact",who+select("topic","What is it about?",[("general","General question"),("services","A service"),("feedback","Feedback"),("work","Working with us")],True)+field("message","Your message","area",full=True,hint="Please do not include health details. We can talk about those by phone."),"Send message")+'</section>' if ON else "")+
 faq([("Do I need an appointment?","Not for prescriptions or quick questions. For vaccines, reviews and travel health, booking saves you a wait."),("Who do I call after hours?","For health advice, dial 8-1-1 for a HealthLink BC nurse. In an emergency, call 9-1-1.")]),
 '<aside class="side"><div class="card"><h3>In an emergency</h3><p>Do not wait for a reply from us.</p><a class="btn" href="tel:911">Call 9-1-1</a></div><div class="card"><h3>Suicide Crisis Helpline</h3><p>Call or text, 24 hours a day</p><a class="btn alt" href="tel:988">Call 9-8-8</a></div></aside>'),cta=False)

# Resources
page("resources/index.html","Health resources | Total Care Pharmacy","Plain-language guides on prescription transfers, travel vaccinations, blister packaging, medicine storage and over-the-counter products.",head("Health resources","Health knowledge for everyday life, in plain language.",art="family")+f'<div class="wrap sec">{arts(ARTS)}</div>')
def rich(b):
    o=""
    for k,x in b: o+={"p":lambda x:f"<p>{x}</p>","h":lambda x:f'<h2 style="font-size:27px;margin-top:42px">{x}</h2>',"l":ticks,"o":lambda x:'<ol style="list-style:decimal;padding-left:26px">'+"".join(f'<li style="padding:5px 0 5px 6px">{i}</li>' for i in x)+'</ol>'}[k](x)
    return o
for a in ARTS:
    more='<nav class="card" aria-label="More resources"><h3>Read next</h3><ul>'+"".join(f'<li><a href="@/resources/{x["slug"]}.html">{x["name"]}</a></li>' for x in [*ARTS,*ARTS][ARTS.index(a)+1:ARTS.index(a)+5])+'</ul></nav>'
    page(f'resources/{a["slug"]}.html',f'{a["name"]} | Total Care Pharmacy',a["short"],head(a["name"],a["short"],[("resources/index.html","Health resources")],a["art"])+layout(rich(a["body"])+note("This is general information","It does not replace advice from someone who knows your health. Ask a pharmacist about your own situation."),side(more)))

page("privacy.html","Privacy | Total Care Pharmacy","How Total Care Pharmacy handles personal and health information.",head("Privacy","What we collect, why, and what you can ask for.")+layout(
 block("grid","In the pharmacy",[("What we collect","Your name, contact details, health number, coverage, and information about your medicines and health."),("Why","To fill prescriptions safely, bill your benefits, and contact you about your care."),("Who sees it","Our pharmacy team, and people involved in your care or billing, when it is needed or the law requires it. Prescriptions in BC are recorded in PharmaNet."),("How it is protected","We limit access to staff who need it and follow BC privacy law and College of Pharmacists of BC rules.")])+
 block("list","On this website",["We do not use advertising or tracking cookies.",*(["If you send a form, we use what you wrote only to respond to you."] if ON else []),"Fonts are loaded from Google, which receives your IP address when a page opens.","Links to maps and other sites follow the privacy rules of those sites."])+
 block("list","You can ask us to",["show you the information we have about you","correct something that is wrong","explain who has seen your information"])+P(f"To ask a question or raise a concern, call {C.PHONE} and ask for the pharmacy manager. You can also contact the Office of the Information and Privacy Commissioner for BC."),side()),cta=False)
page("terms.html","Terms of use | Total Care Pharmacy","Terms for using the Total Care Pharmacy website.",head("Terms of use","A few things to know about this website.")+layout(
 P("The information on this site is general. It is not medical advice, and reading it does not replace speaking with a pharmacist, doctor or nurse.","Health programs, coverage and vaccine rules change. We try to keep pages current, but please confirm with us before you rely on them.","Do not use this website in an emergency. Call 9-1-1.",*(["A request sent through this site is not complete until we contact you to confirm it."] if ON else []),"Photos and video on this site are for illustration. They do not show our staff, our customers or our store.","The words, design and logo on this site belong to Total Care Pharmacy unless we say otherwise. Links to other sites are there to help you, and we do not control what is on them."),side()),cta=False)
page("404.html","Page not found | Total Care Pharmacy","This page could not be found.",head("We cannot find that page","It may have moved. Try the menu above, or give us a call.",drawing="lost"))
if C.BASE_URL:
    (OUT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{C.BASE_URL}/{p.replace('index.html','')}</loc></url>" for p in PAGES if p!="404.html")+"</urlset>",encoding="utf8")
print(len(PAGES),"pages built")
