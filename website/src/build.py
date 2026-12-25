"""Builds the Total Care website into ../public. Run: python src/build.py"""
import json, os, pathlib, re, shutil
from html import escape as e
import config as C
from art import SPRITE, ic, use
from services import S, CATS
from pages import ARTS, HOMEFAQ
SRC=pathlib.Path(__file__).parent; OUT=pathlib.Path(os.environ.get("TEST_OUT",SRC.parent/"public")); A=OUT/"assets"; A.mkdir(parents=True,exist_ok=True)
C.FORM_ENDPOINT=os.environ.get("TEST_FORM",C.FORM_ENDPOINT); ON=bool(C.FORM_ENDPOINT)  # ON: online forms. Off: call-us panels.
(OUT/"services").mkdir(exist_ok=True); (OUT/"resources").mkdir(exist_ok=True)
for f in("site.css","site.js","logo-label.svg"): shutil.copy(SRC/f,A/f)
(A/"illustrations").mkdir(exist_ok=True)
for f in (SRC/"illustrations").glob("*.svg"): shutil.copy(f,A/"illustrations"/f.name)
(A/"photos").mkdir(exist_ok=True)
(A/"video").mkdir(exist_ok=True)
for f in (SRC/"video").iterdir(): shutil.copy(f,A/"video"/f.name)
for f in (SRC/"photos").glob("*.jpg"):
    shutil.copy(f,A/"photos"/f.name); small=A/"photos"/f"{f.stem}-640.jpg"
    try:  # small copy for cards and phones
        from PIL import Image
        Image.open(f).convert("RGB").resize((640,480),Image.LANCZOS).save(small,quality=74,optimize=True,progressive=True)
    except ImportError:
        print("Pillow is not installed, so small photos are full size:",f.name); shutil.copy(f,small)
(A/"icon.svg").write_text((SRC/"logo-mark.svg").read_text(encoding="utf8"),encoding="utf8")
TEL="tel:+1"+re.sub(r"\D","",C.PHONE); CAT=dict(CATS); BY={s["slug"]:s for s in S}; PAGES=[]
NAV=[("prescriptions.html","Prescriptions"),("SERV","Services"),("resources/index.html","Resources"),("about.html","About"),("contact.html","Contact")]
PHOTOS=dict(advice="A pharmacist showing a pill bottle to a customer",shelves="A pharmacist taking medicine from a shelf",pharmacist="A pharmacist reaching for a box on a shelf",choosing="Two people reading the label on a product",organizer="A weekly pill organizer",capsules="Orange and white capsules spilling from a bottle",monitor="A blood pressure cuff and monitor on an arm",vaccine="A bandage going on after a vaccine",mortar="Hands using a mortar and pestle",wheelchair="A woman walking with a man who is pushing a wheelchair",suitcase="Someone packing a suitcase",vancouver="Vancouver towers with mountains behind",
 delivery="A person handing over a parcel",consult="An older man talking with a health professional",ashtray="An ashtray full of cigarette ends",returns="Open pill bottles with tablets spilling out",vial="Gloved hands filling a syringe from a vial",flushot="A gloved hand giving a vaccine in the arm",glucose="Hands using a blood sugar meter",hands="Two people holding hands in support",phonecall="A woman smiling on a phone call",firstaid="An open first aid kit",planner="An open planner and a pen on a desk",reading="An open book, coffee and glasses",trail="A path through a green forest",aisle="A pharmacist standing between tall shelves",clinic="A smiling health professional talking with a woman")
# The photo for each service, on its card and its page.
LEAD={"prescription-delivery":"delivery","blister-packs":"organizer","prescription-renewals":"shelves","medication-reviews":"consult","compounding":"mortar","minor-ailments":"choosing","blood-pressure-checks":"monitor","quit-smoking":"ashtray","home-monitoring":"glucose","medical-supplies":"wheelchair","medication-return":"returns","flu-and-routine-vaccines":"flushot","publicly-funded-vaccines":"vaccine","private-vaccines":"vial","travel-health":"suitcase","opioid-agonist-treatment":"hands"}
def pic(n,cls="",lazy=True,sizes="(max-width:900px) 92vw, 600px",alt=True):
    return f'<img class="{cls} photo" src="@/assets/photos/{n}.jpg" srcset="@/assets/photos/{n}-640.jpg 640w, @/assets/photos/{n}.jpg 1200w" sizes="{sizes}" width="1200" height="900" alt="{PHOTOS[n] if alt else ""}"{" loading=lazy" if lazy else ""}>'
def ill(n,cls="ill",lazy=True):  # decorative, the text beside it says the same
    w,h=re.search(r'viewBox="0 0 (\d+) (\d+)"',(SRC/"illustrations"/f"{n}.svg").read_text()).groups()
    return f'<img class="{cls}" src="@/assets/illustrations/{n}.svg" width="{w}" height="{h}" alt=""{" loading=lazy" if lazy else ""}>'
CARD=dict(sizes="(max-width:600px) 220px, 400px",alt=False)  # the card title already names it
def call(cls="btn",t=None): return f'<a class="{cls}" href="{TEL}">{ic("phone",20)}{t or "Call "+C.PHONE}</a>'
def page(path,title,desc,body,cta=True,schema=None):
    r="../" if "/" in path else ""; L=lambda p:r+p
    mega="".join(f'<div><b>{n}</b><ul>'+"".join(f'<li><a href="{L("services/"+s["slug"]+".html")}">{s["name"]}</a></li>' for s in S if s["cat"]==k)+(f'<li><a href="{L("services/index.html")}">See every service</a></li>' if k=="substance" else "")+"</ul></div>" for k,n in CATS)
    nav=""
    for h,n in NAV:
        if h=="SERV": nav+=f'<div class="drop"><button type="button" aria-expanded="false" aria-controls="mega">Services{ic("down",18)}</button><div class="mega" id="mega"><div class="wrap">{mega}</div></div></div>'
        else: nav+=f'<a href="{L(h)}"{" aria-current=page" if h==path else ""}>{n}</a>'
    canon=f'<link rel="canonical" href="{C.BASE_URL}/{path.replace("index.html","")}">' if C.BASE_URL else ""
    if C.PREVIEW or path=="404.html": canon+='<meta name="robots" content="noindex">'
    # The host shows 404.html at any depth, where relative links break, so send deep addresses to the real page.
    if path=="404.html": canon+="<script>(()=>{const s=location.pathname.split('/'),r=location.hostname.endsWith('github.io')?2:1;if(location.protocol!='file:'&&s.length>r+1)location.replace(s.slice(0,r).join('/')+'/404.html')})()</script>"
    sch=f'<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script>' if schema else ""
    end=f'<section class="band cta"><div class="wrap duo">{pic("phonecall").replace("@/",r)}<div><h2>Questions? Talk to a pharmacist.</h2><p>Call, or come in and ask. You do not need an appointment to talk to us.</p><div class="acts">{call("btn lt")}<a class="btn ol" href="{L("contact.html")}">Find us</a></div></div></div></section>' if cta else '<div style="height:40px"></div>'
    html=f'''<!DOCTYPE html>
<html lang="en-CA"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}">{canon}
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta name="theme-color" content="#1c4026"><link rel="icon" href="{L("assets/icon.svg")}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" media="print" onload="this.media='all'" href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600&display=swap"><link rel="stylesheet" href="{L("assets/site.css")}">{sch}</head>
<body>{SPRITE}<a class="skip" href="#main">Skip to content</a>
<div class="util"><div class="wrap"><a href="{C.MAP_URL}">{ic("pin",17)}{C.STREET}<span class="hide">, Vancouver</span></a><span class="hide">{ic("clock",17)}{C.HOURS}</span><a class="end" href="{TEL}">{ic("phone",17)}{C.PHONE}</a></div></div>
<header class="head"><div class="wrap"><a class="logo" href="{L("index.html")}"><img src="{L("assets/logo-label.svg")}" width="256" height="52" alt="Total Care Pharmacy home"></a><button class="burger" type="button" aria-expanded="false" aria-controls="nav">{ic("menu",22)}Menu</button><nav class="nav" id="nav" aria-label="Main">{nav}<a class="btn" href="{L("refill.html")}">Refill</a></nav><button class="helpb hb" type="button" aria-haspopup="dialog">{ic("help",22)}Help</button></div></header>
<main id="main">{body.replace("@/",r)}{end}</main>
<footer><div class="wrap"><div><a class="flogo" href="{L("index.html")}"><img src="{L("assets/logo-label.svg")}" width="236" height="48" alt="Total Care Pharmacy home"></a><p class="land">Your neighbourhood pharmacy on East Hastings.</p></div>
<div><h2>Pharmacy</h2><ul>{"".join(f'<li><a href="{L(h)}">{n}</a></li>' for h,n in [("refill.html","Refill a prescription"),("transfer.html","Transfer your prescriptions"),("book.html","Book a visit"),("prescriptions.html","How it works")])}</ul></div>
<div><h2>About us</h2><ul>{"".join(f'<li><a href="{L(h)}">{n}</a></li>' for h,n in [("services/index.html","All services"),("about.html","Who we are"),("careers.html","Work with us"),("resources/index.html","Resources"),("contact.html","Contact")])}</ul></div>
<div><h2>Visit or call</h2><ul><li><a href="{C.MAP_URL}">{C.STREET}<br>{C.CITY}<br>{C.POSTAL}</a></li><li><a href="{TEL}">{C.PHONE}</a></li><li style="color:#dbe5da;padding:5px 0">{C.HOURS}</li></ul></div>
<div class="legal"><span>© 2026 {C.NAME}</span><a href="{L("privacy.html")}">Privacy</a><a href="{L("terms.html")}">Terms of use</a><span>In an emergency, call 9-1-1.</span></div></div></footer>
<div class="bar"><a href="{TEL}">{ic("phone",22)}Call</a><a href="{L("refill.html")}">{ic("pill",22)}Refill</a><button class="helpb" type="button" aria-haspopup="dialog">{ic("help",22)}Help</button></div>
<dialog class="help" aria-labelledby="helpt"><header><div><h2 id="helpt">How can we help?</h2></div><button type="button" aria-label="Close">{ic("close",24)}</button></header>
<a href="{TEL}">{ic("phone",26)}<div><b>Call the pharmacy</b><span>{C.PHONE}</span></div></a><a href="{L("refill.html")}">{ic("pill",26)}<div><b>Refill a prescription</b><span>Have your prescription number ready</span></div></a><a href="{L("transfer.html")}">{ic("swap",26)}<div><b>Transfer your prescriptions</b><span>We contact your old pharmacy</span></div></a><a href="tel:988">{ic("heart",26)}<div><b>9-8-8 Suicide Crisis Helpline</b><span>Call or text, any time</span></div></a><a href="tel:811">{ic("chat",26)}<div><b>HealthLink BC nurse line</b><span>Dial 8-1-1, any time</span></div></a><a href="tel:911">{ic("plus",26)}<div><b>Emergency</b><span>Call 9-1-1</span></div></a></dialog>
<script src="{L("assets/site.js")}" type="module"></script></body></html>'''
    html=html.replace(' type="module"',' defer')
    (OUT/path).write_text(html,encoding="utf8"); PAGES.append(path)
def head(h1,lead,crumbs=(),art="reading",task=False,drawing=""):
    c="".join(f'<a href="@/{h}">{n}</a><span aria-hidden="true">/</span>' for h,n in [("index.html","Home"),*crumbs])
    return f'<div class="phead{" task" if task else ""}"><div class="wrap"><div><nav class="crumb" aria-label="Breadcrumb">{c}<span aria-current="page">{h1 if len(h1)<44 else "This page"}</span></nav><h1>{h1}</h1><p class="lead">{lead}</p></div>{ill(drawing,"hill",False) if drawing else pic(art,"hpic",False)}</div></div>'
def faq(q,h="Questions people ask",art=""): return f'<section class="faq">'+(f'<div class="faqtop"><h2>{h}</h2>{ill(art)}</div>' if art else f'<h2>{h}</h2>')+"".join(f'<details><summary>{a}</summary><p>{b}</p></details>' for a,b in q)+'</section>'
DRAWN={"prescription-delivery":"delivery","blister-packs":"blister","prescription-renewals":"renewal","minor-ailments":"ailment","flu-and-routine-vaccines":"vaccine","opioid-agonist-treatment":"oat"}  # home page cards
def svc(items,cls=""): return f'<div class="svc {cls}">'+"".join(f'<a href="@/services/{s["slug"]}.html">{ill("card-"+DRAWN[s["slug"]],"") if cls=="six" else pic(LEAD[s["slug"]],**CARD)}<div><h3>{s["name"]}</h3><p>{s["short"]}</p></div></a>' for s in items)+'</div>'
def steps(x,pics=()): return f'<ol class="steps{" pics" if pics else ""}">'+"".join(f'<li>{ill(pics[i]) if pics else ""}<h3>{a}</h3><p>{b}</p></li>' for i,(a,b) in enumerate(x))+'</ol>'
def grid(x): return '<div class="grid2">'+"".join(f'<div><h3>{a}</h3><p>{b}</p></div>' for a,b in x)+'</div>'
def ticks(x): return '<ul class="ticks">'+"".join(f'<li>{a}</li>' for a in x)+'</ul>'
def table(x): return '<table><tbody>'+"".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a,b in x)+'</tbody></table>'
def note(h,t): return f'<section class="note"><h2>{h}</h2><p>{t}</p></section>'
def block(k,h,x):
    if k=="note": return note(h,x)
    inner={"steps":steps,"grid":grid,"list":ticks,"table":table,"chips":lambda x:'<ul class="chips">'+"".join(f'<li>{a}</li>' for a in x)+'</ul>',"split":lambda x:'<div class="split">'+"".join(f'<div><h3>{a}</h3>{ticks(b)}</div>' for a,b in x)+'</div>'}[k](x)
    return f'<section><h2>{h}</h2>{inner}</section>'
def side(extra="",topic=""): return f'<aside class="side"><div class="card"><h3>Talk to us</h3><p>{C.HOURS if C.HOURS.startswith("Call") else "Open "+C.HOURS}</p>{call()}<a class="btn alt" href="@/book.html{"?for="+topic if topic else ""}">Ask for a visit</a></div>{extra}</aside>'
def rel(items,h): return f'<nav class="card" aria-label="{h}"><h3>{h}</h3><ul>'+"".join(f'<li><a href="@/services/{s["slug"]}.html">{s["name"]}</a></li>' for s in items)+'</ul></nav>'
def layout(main,sd): return f'<div class="wrap page"><div class="main">{main}</div>{sd}</div>'
P=lambda *t:"".join(f"<p>{x}</p>" for x in t)

# Home
arts=lambda items:'<div class="arts">'+"".join(f'<a href="@/resources/{a["slug"]}.html">{pic(a["art"],**CARD)}<h3>{a["name"]}</h3><p>{a["short"]}</p></a>' for a in items)+'</div>'
# The six services on the home page. The rest are one tap away.
MAIN=("prescription-delivery","blister-packs","prescription-renewals","minor-ailments","flu-and-routine-vaccines","opioid-agonist-treatment")
assert all(k in BY for k in MAIN)
tiles=[("transfer.html","swap","Switch to us","We handle the whole transfer for you."),("book.html","chat","Book a visit","Set a time to talk with our pharmacist."),("services/travel-health.html","plane","Travel health","Get vaccines and advice before you go."),("services/index.html","plus","All services","See all the ways that we can help you.")]
page("index.html","Pharmacy on East Hastings, Vancouver | Total Care Pharmacy",f"Total Care Pharmacy at {C.STREET}, Vancouver. Refill or transfer a prescription, get a vaccine, or talk to a pharmacist. Call {C.PHONE}.",
f'''<section class="hero"><div class="wrap">{use("eagle","eagle-h")}<h1>Your East Hastings pharmacy in Vancouver</h1><p>Refill a prescription, get a vaccine, or ask a pharmacist for advice. Walk in at {C.STREET}, or call us first.</p><div class="acts"><a class="btn" href="@/refill.html">{ic("pill",20)}Refill a prescription</a>{call("btn alt")}</div><a class="more" href="@/transfer.html">New here? Transfer your prescriptions {ic("arrow",20)}</a></div><div class="film"><picture><source media="(max-width:1280px)" srcset="@/assets/video/hero-small.jpg"><img src="@/assets/video/hero.jpg" width="1280" height="720" alt="A pharmacist talking with a customer at the counter"></picture><video muted loop playsinline preload="none" aria-hidden="true" data-src="@/assets/video/hero.mp4" data-small="@/assets/video/hero-small.mp4"></video><button class="play" type="button" hidden>Pause video</button></div></section>
<div class="wrap"><div class="quick">{"".join(f'<a href="@/{h}">{ic(i,30)}<b>{a}</b><span>{b}</span></a>' for h,i,a,b in tiles)}</div></div>
<section class="wrap sec duo intro">{pic("advice")}<div><h2>Someone who takes the time</h2><p>Medicine is easier when it is explained. Ask us what a pill is for, whether two things mix, or what to do if you miss a dose.</p><ul class="ticks"><li>Plain answers, without the jargon</li><li>A private place to talk when you need one</li><li>Family and friends are welcome to join you</li></ul><a class="more" href="@/about.html">Get to know us {ic("arrow",20)}</a></div></section>
<section class="tint"><div class="wrap sec"><div class="top"><h2>What we can help with</h2><a class="more" href="@/services/index.html">See all {len(S)} services {ic("arrow",20)}</a></div>{svc([BY[k] for k in MAIN],"six")}</div></section>
<section class="wrap sec duo flip"><div><h2 style="margin-bottom:34px">Changing pharmacies is simple</h2>{steps([("Tell us who you are","Call, come in, or use the online form." if ON else "Call us, or come in and see us in person."),("We make the switch","We contact your old pharmacy for you."),("We check your list","A pharmacist checks all your medicines."),("Pick up or delivery","Choose the one that works best for you.")],("call","switch","check","bag"))}</div>{pic("pharmacist")}</section>
<section class="wrap" style="padding-bottom:clamp(60px,8vw,104px)"><div class="top"><h2>Good to know</h2><a class="more" href="@/resources/index.html">All resources {ic("arrow",20)}</a></div>{arts(ARTS)}</section>
<div class="wrap duo top-a" style="padding-bottom:clamp(60px,8vw,104px)">{faq([(a,b if ON else b.replace("Call us or use the transfer form.","Call us or come in.")) for a,b in HOMEFAQ],art="ask")}<div class="card visit">{pic("vancouver")}<h3>Come and see us</h3><p>{C.STREET}<br>{C.CITY} {C.POSTAL}</p><a class="more" href="{C.MAP_URL}">Get directions {ic("arrow",20)}</a></div></div>''',
schema={"@context":"https://schema.org","@type":"Pharmacy","name":C.NAME,"telephone":"+1-"+C.PHONE,"address":{"@type":"PostalAddress","streetAddress":C.STREET,"addressLocality":"Vancouver","addressRegion":"BC","postalCode":C.POSTAL,"addressCountry":"CA"}})

# Services
page("services/index.html","Pharmacy services in Vancouver | Total Care Pharmacy","Delivery, blister packs, renewals, vaccines, minor ailments, travel health and opioid agonist treatment at Total Care Pharmacy.",
 head("Services","Sixteen ways we can help. If you do not see what you need, ask us.",art="clinic")+'<div class="wrap" style="padding-bottom:50px">'+"".join(f'<section style="padding-top:52px"><h2 style="margin-bottom:22px">{n}</h2>{svc([s for s in S if s["cat"]==k])}</section>' for k,n in CATS)+'</div>')
for s in S:
    same=[x for x in S if x["cat"]==s["cat"] and x is not s] or [BY["quit-smoking"],BY["medication-reviews"],BY["prescription-delivery"]]
    page(f'services/{s["slug"]}.html',f'{s["name"]} | Total Care Pharmacy Vancouver',s["short"]+" Total Care Pharmacy, East Hastings, Vancouver.",
     head(s["h1"],s["lead"],[("services/index.html","Services")],LEAD[s["slug"]]).replace('<span aria-current="page">'+s["h1"],'<span aria-current="page">'+s["name"])+layout(P(*s["intro"])+"".join(block(*b) for b in s["blocks"])+faq(s["faqs"]),side(rel(same,"Related services"),s["slug"])))

page("prescriptions.html","Prescriptions, refills and transfers | Total Care Pharmacy","How to fill, refill or transfer a prescription at Total Care Pharmacy on East Hastings in Vancouver.",
 head("Prescriptions","New prescription, refill, or a transfer from another pharmacy. Here is how it works.",art="pharmacist")+layout(
 P("Your prescriber can send a prescription straight to us, or you can bring in the paper copy. Before you take anything new, a pharmacist will explain what it is for, how to take it, and what to watch out for.")+
 block("steps","Filling a prescription",[("Get it to us","Your prescriber sends it here, or you bring it in yourself."),("We check it","We look at your allergies, other medicines and coverage."),("We talk it over","You hear how to take it, and you can ask us any question."),("You choose","Pick it up at our counter, or ask our team about delivery.")])+
 block("split","Refill or renewal?",[("A refill",["your prescription has repeats left","give us the number on the label","call when you have about a week left"]),("A renewal",["no repeats are left","a pharmacist may be able to renew it","we contact your prescriber if we cannot"])])+
 block("note","Do not run out","If you are down to your last few doses, call us now. In many cases a pharmacist can give you enough to get by.")+
 f'<section><h2>Make it easier</h2>{svc([BY[k] for k in("prescription-delivery","blister-packs","prescription-renewals","medication-reviews")])}</section>'+
 faq([("What does it cost?","It depends on the medicine and your coverage. We check PharmaCare and private plans, and tell you the price before you pay."),("Can I ask for the generic?","Yes. Generics have the same active ingredient and usually cost less. We will tell you when there is one."),("Can someone pick up for me?","Yes, in most cases. Let us know who is coming. They may need to show ID.")]),
 f'<aside class="side"><div class="card"><h3>Ready to start?</h3><a class="btn" href="@/refill.html">Refill a prescription</a><a class="btn alt" href="@/transfer.html">Transfer your prescriptions</a>{call("btn alt")}</div></aside>'))


page("about.html","About Total Care Pharmacy | East Hastings, Vancouver","Who we are and how we care for people at Total Care Pharmacy on East Hastings in Vancouver.",
 head("Who we are","A neighbourhood pharmacy, here to look after everyone who lives nearby.",art="advice")+layout(
 P("Many people have felt rushed or judged when they asked for help with their health. We know trust is earned in small ways: being greeted, being listened to, and being told the truth about your medicine.","That is the pharmacy we want to be, on every visit.")+
 block("grid","What you can expect from us",[("We listen first","You know your body and your life. We start there."),("We speak plainly","No jargon. If we use a word you do not know, stop us."),("We respect your choices","Your family, your culture and your own remedies have a place in your care."),("We keep it private","What you tell us stays between us and your care team."),("We do not judge","Whatever brought you in, you are welcome."),("We own our mistakes","If we get something wrong, tell us, and we will work to make it right.")])+
 block("note","The eagle and the land","Our logo brings together an eagle, the mountains, cedars, a river and a mortar and pestle. This place, and caring for the people who live here, are at the centre of what we do.")+
 faq([("How do I give feedback or make a complaint?","Ask for the pharmacy manager, by phone or in person. If you are not satisfied, you can contact the College of Pharmacists of BC, which regulates pharmacies."),("Can I bring family with me?","Always. Bring whoever helps you feel at ease.")]),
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
 transfer=("Transfer with one call","Call us and we will contact your old pharmacy for you.",["your name and date of birth","the name of your current pharmacy, and its phone number if you know it","which medicines to transfer, or just say all of them"]),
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
page("refill.html","Refill a prescription | Total Care Pharmacy","Ask for a prescription refill at Total Care Pharmacy in Vancouver.",head("Refill a prescription","Have your bottle or blister pack label handy.",art="capsules",task=True)+layout(form("refill",who+field("dob","Date of birth","date",hint="So we find the right record.")+select("how","How would you like it?",[("pickup","Pick up"),("delivery","Delivery")])+field("rx","Prescription numbers","area",full=True,hint="The number is on the label. You can list more than one."),"Send refill request")+urgent,visit),cta=False)
page("transfer.html","Transfer your prescriptions | Total Care Pharmacy","Transfer your prescriptions to Total Care Pharmacy on East Hastings. We contact your old pharmacy for you.",head("Transfer your prescriptions","Tell us where they are now. We do the rest.",art="aisle",task=True)+layout(form("transfer",who+field("dob","Date of birth","date")+field("oldphone","Your pharmacy’s phone number","tel",req=False)+field("old","Name of your current pharmacy",full=True)+field("meds","Which medicines?","area",req=False,full=True,hint="Leave this empty to transfer all of them."),"Ask for a transfer")+note("On opioid agonist treatment or another controlled medicine?",f"Please call us at {C.PHONE} instead, so we can plan the timing with you." if ON else "Please tell us when you call, so we can plan the timing with you.")+f'<p><a class="more" href="@/resources/transfer-your-prescriptions.html">What happens when you change pharmacies {ic("arrow",20)}</a></p>',visit),cta=False)
page("book.html","Book a visit | Total Care Pharmacy","Ask for a pharmacist visit at Total Care Pharmacy: vaccines, minor ailments, medication reviews and travel health.",head("Book a visit","Pick what you need and a time that suits you. We will call to confirm." if ON else "Vaccines, reviews, travel health or a quiet talk with a pharmacist.",art="planner",task=True)+layout(form("visit",who+select("topic","What is the visit for?",[(s["slug"],s["name"]) for s in S]+[("other","Something else")],True)+field("day","Preferred day","date",req=False)+select("time","Time of day",[("any","Any time"),("morning","Morning"),("afternoon","Afternoon")])+field("access","Anything that would make the visit easier?","area",req=False,full=True,hint="For example: a private space, a support person, or help with stairs. Please leave out medical details."),"Ask for this visit")+note("No appointment?","You can also walk in. A booked visit means less waiting."),visit),cta=False)
page("contact.html","Contact Total Care Pharmacy | East Hastings, Vancouver","Phone, location and contact form for Total Care Pharmacy on East Hastings Street in Vancouver.",head("Contact us","Call, come in, or send a message." if ON else "Call us or come in.",art="vancouver",task=True)+layout(
 f'<div class="split"><div><h3>Phone</h3><p>{C.HOURS}</p>{call()}</div><div><h3>Location</h3><p>{C.STREET}<br>{C.CITY}<br>{C.POSTAL}</p><p><a class="more" href="{C.MAP_URL}">Get directions {ic("arrow",20)}</a></p></div></div>'+('<section><h2>Send a message</h2>'+form("contact",who+select("topic","What is it about?",[("general","General question"),("services","A service"),("feedback","Feedback"),("work","Working with us")],True)+field("message","Your message","area",full=True,hint="Please do not include health details. We can talk about those by phone."),"Send message")+'</section>' if ON else "")+
 faq([("Do I need an appointment?","Not for prescriptions or quick questions. For vaccines, reviews and travel health, booking saves you a wait."),("Who do I call after hours?","For health advice, dial 8-1-1 for a HealthLink BC nurse. In an emergency, call 9-1-1.")]),
 '<aside class="side"><div class="card"><h3>In an emergency</h3><p>Do not wait for a reply from us.</p><a class="btn" href="tel:911">Call 9-1-1</a></div><div class="card"><h3>Suicide Crisis Helpline</h3><p>Call or text, 24 hours a day</p><a class="btn alt" href="tel:988">Call 9-8-8</a></div></aside>'),cta=False)

# Resources
page("resources/index.html","Health resources | Total Care Pharmacy","Short, plain-language guides on transferring your prescriptions and on naloxone.",head("Resources","Short guides in plain language.")+f'<div class="wrap sec">{arts(ARTS)}</div>')
def rich(b):
    o=""
    for k,x in b: o+={"p":lambda x:f"<p>{x}</p>","h":lambda x:f'<h2 style="font-size:27px;margin-top:42px">{x}</h2>',"l":ticks,"o":lambda x:'<ol style="list-style:decimal;padding-left:26px">'+"".join(f'<li style="padding:5px 0 5px 6px">{i}</li>' for i in x)+'</ol>'}[k](x)
    return o
for a in ARTS:
    more='<nav class="card" aria-label="More resources"><h3>Read next</h3><ul>'+"".join(f'<li><a href="@/resources/{x["slug"]}.html">{x["name"]}</a></li>' for x in ARTS if x is not a)+'</ul></nav>'
    page(f'resources/{a["slug"]}.html',f'{a["name"]} | Total Care Pharmacy',a["short"],head(a["name"],a["short"],[("resources/index.html","Resources")],a["art"])+layout(rich(a["body"])+note("This is general information","It does not replace advice from someone who knows your health. Ask a pharmacist about your own situation."),side(more)))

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
