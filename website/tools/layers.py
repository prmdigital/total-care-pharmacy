"""Cuts the drawings into still and moving parts. Run after a drawing changes: python tools/layers.py  (needs Playwright + Chrome)

Reads  src/illustrations/*.svg        the original drawings, never changed
Writes src/illustrations/live/*.svg   NAME.svg = whole drawing, NAME-base.svg = without its moving parts, NAME-1.svg ... = each moving part
       src/illustrations/live/live.json   sizes, turning points and eyes, read by build.py

Every card is redrawn on the same 2524 x 1578 canvas, scaled so all faces are the same height (FACE).
The counters all show the same small height, about 148 units: y sets how far down a scene sits.
"""
import json,pathlib,io
from playwright.sync_api import sync_playwright
SRC=pathlib.Path(__file__).resolve().parent.parent/"src"/"illustrations"; OUT=SRC/"live"; OUT.mkdir(exist_ok=True)
CARD=(2524,1578); FACE=405   # hair top to chin, on the card canvas
# head: top/chin = measured face height; cut = outline of the part, going round the outside; neck = where it meets the body, left to right
# turn = turning point; eyes = x,y,rx,ry ; skin = colour of the closed lid ; deg/sec = how far and how slowly it moves
def head(top,chin,cut,neck,turn,eyes,skin,deg=3.6,sec=6): return dict(k="nod",top=top,chin=chin,cut=cut,neck=neck,turn=turn,eyes=eyes,skin=skin,deg=deg,sec=sec)
A={
"card-vaccine":dict(s=.88,x=150,y=101,parts=[
  head(98,577,[(1010,570),(1160,480),(1160,60),(560,60),(560,440)],[(640,478),(700,520),(770,560),(836,598),(862,572),(940,592)],(770,540),[(935,367,16,20),(1027,388,14,18)],"#e3a06a"),
  head(284,727,[(1945,790),(2220,820),(2220,240),(1560,240),(1560,745)],[(1740,745),(1762,772),(1850,775),(1936,772)],(1850,760),[(1683,512,11,17),(1763,532,15,20)],"#e3a06a",3.2,7)]),
"card-travel":dict(s=1.03,x=-50,y=174,parts=[
  head(112,498,[(860,520),(980,440),(980,70),(540,70),(540,440)],[(597,470),(640,500),(700,522),(752,520),(775,506)],(700,510),[(813,335,12,16),(876,342,6,12)],"#eba574"),
  head(255,650,[(2010,690),(2200,640),(2230,220),(1690,220),(1690,690)],[(1840,690),(1862,700),(1930,715),(1995,690)],(1920,690),[(1798,465,11,16)],"#eba574",3.2,7),
  dict(k="sway",cut=[(1000,884),(1050,846),(1110,836),(1112,794),(1310,758),(1345,935),(1338,1000),(1258,1032),(1168,1054),(1140,985),(1060,975),(1000,1000)],neck=[(934,1024),(930,924)],lap=(14,0),turn=(930,970),deg=2.2,sec=5),
  dict(k="sway",cut=[(0,740),(345,740),(345,1040),(190,1085),(130,1085),(0,1040)],turn=(160,1090),deg=4,sec=5)]),
"card-renewal":dict(s=1.119,x=-131,y=100,parts=[
  head(168,530,[(1160,530),(1230,440),(1230,130),(800,130),(800,430)],[(885,480),(920,510),(985,540),(1045,545),(1062,532)],(975,525),[(1045,371,13,17),(1130,371,13,17)],"#e2aa6e"),
  dict(k="spin",cut=[(1390,320),(1990,320),(1990,920),(1390,920)],turn=(1689,620),deg=0,sec=16,only=True),
  dict(k="sway",cut=[(1590,480),(1785,480),(1785,760),(1590,760)],turn=(1685,625),deg=5,sec=5,skip=True)]),
"card-compound":dict(s=.88,x=185,y=277,parts=[
  head(98,585,[(1440,560),(1600,440),(1600,50),(930,50),(930,470),(1075,488)],[(1115,485),(1180,540),(1262,608),(1290,585),(1335,578)],(1215,550),[(1302,388,17,20),(1413,420,16,18)],"#eba574"),
  dict(k="stir",cut=[(960,1085),(1000,1085),(1050,1112),(1080,1142),(1096,1142),(1092,1098),(1148,1052),(1138,955),(1130,890),(1080,890),(985,878),(935,925)],neck=[(882,1000),(905,1138)],lap=(14,0),under=("#ffffff",None),turn=(885,1070),deg=4.5,sec=3.2)]),
"card-blister":dict(s=.971,x=5,y=65,parts=[
  head(113,530,[(1140,560),(1240,460),(1240,70),(700,70),(700,560),(860,532)],[(890,512),(930,545),(1000,560),(1038,564),(1052,540)],(970,540),[(1054,347,14,19),(1144,352,13,18)],"#eba574"),
  dict(k="sway",cut=[(1115,640),(1190,612),(2070,600),(2070,1165),(1300,1165),(1115,1130)],under=("#ffffff",[(1115,640),(1190,617),(1260,700),(1290,900),(1297,1165),(1115,1165)]),erase=("#ffffff",[(1100,1098),(1252,1098),(1262,1190),(1100,1190)]),turn=(1180,1120),deg=2,sec=5),
  dict(k="fix",cut=[(1100,1098),(1215,1098),(1226,1112),(1250,1130),(1246,1160),(1180,1192),(1100,1202)],turn=(1100,1100))]),
"card-ailment":dict(s=.87,x=151,y=117,parts=[
  head(126,570,[(960,590),(1100,480),(1100,90),(490,90),(490,470),(600,515)],[(665,492),(720,540),(780,570),(822,588),(845,562),(880,580)],(765,550),[(908,388,14,19),(989,406,10,17)],"#eba574"),
  head(74,562,[(2030,440),(2080,200),(2080,40),(1520,40),(1520,590),(1800,580)],[(1832,572),(1900,560),(1960,520),(2008,455)],(1910,540),[(1682,373,14,18)],"#eba574",3.2,7),
  dict(k="sway",cut=[(1050,955),(1130,926),(1235,960),(1288,1022),(1270,1042),(1228,1052),(1165,1060),(1140,1048),(1070,1088)],neck=[(1012,1114),(998,1008)],lap=(14,0),turn=(1000,1060),deg=3.4,sec=4)]),
"card-oat":dict(s=.97,x=38,y=126,parts=[
  head(180,570,[(782,584),(964,536),(964,129),(429,129),(429,568),(562,566)],[(587,557),(621,584),(664,605),(712,616),(741,602),(747,584)],(680,590),[(776,397,12,17),(858,400,11,16)],"#eba574"),
  head(110,552,[(2132,450),(2132,86),(1628,86),(1628,579),(1821,573)],[(1853,559),(1886,584),(1928,578),(1982,541),(2048,482)],(1940,540),[(1754,361,12,19)],"#eba574",3.2,7),
  dict(k="sway",cut=[(1028,739),(1286,728),(1286,859),(1189,897),(1136,905),(1050,921)],neck=[(970,948),(970,827)],lap=(14,0),turn=(950,900),deg=2.2,sec=5)]),
"switch":dict(face=(16,420),parts=[
  head(16,420,[(1120,470),(1120,0),(400,0),(400,390),(640,410)],[(655,430),(720,455),(790,450),(815,440),(930,480),(1040,515)],(740,440),[(825,243,13,17),(901,238,9,15)],"#e39c6c",4,6)]),
"call":dict(face=(16,522),parts=[
  head(16,522,[(1240,520),(1240,0),(420,0),(420,505),(650,510)],[(668,535),(760,560),(850,545),(870,555),(985,575),(1080,560),(1130,540)],(780,540),[(820,305,14,19),(928,295,14,18)],"#f0ae84",3.4,6)]),
"check":dict(face=(16,437),parts=[
  head(16,437,[(720,450),(800,300),(800,0),(350,0),(350,390),(430,395)],[(445,395),(500,425),(560,452),(618,460),(632,442)],(540,430),[(616,253,15,19),(712,252,14,18)],"#d19a55",4.5,6)]),
"bag":dict(face=(16,430),parts=[
  head(16,430,[(1240,440),(1290,300),(1290,0),(540,0),(540,440)],[(560,452),(860,452),(900,450),(930,425),(1000,440),(1060,452),(1085,440)],(1000,435),[(1149,243,14,19)],"#f0a878",4,6)|dict(lap=(0,-40)),
  dict(k="sway",cut=[(1430,1215),(1430,1880),(1971,1880),(1971,1215)],neck=[(1850,1215),(1500,1215)],lap=(0,14),turn=(1690,1200),deg=6,sec=3)]),
"ask":dict(parts=[dict(k="lid",eyes=[(465,355,16,19),(552,319,15,18)],skin="#dc9668"),
  dict(k="bob",cut=[(780,0),(1181,0),(1181,590),(780,590)],turn=(970,300),deg=7,sec=4)]),
"lost":dict(parts=[
  head(147,510,[(640,540),(720,450),(720,110),(322,110),(322,300),(300,470)],[(420,490),(470,515),(520,530),(565,535),(575,515)],(500,510),[(544,351,14,18),(634,338,14,18)],"#f0a878",3.6,6),
  dict(k="bob",cut=[(735,0),(940,0),(940,330),(735,330)],turn=(830,170),deg=8,sec=4)]),
}
J="""()=>[...document.querySelectorAll('svg path')].map(e=>{const b=e.getBBox();return [b.x,b.y,b.x+b.width,b.y+b.height,getComputedStyle(e).fill]})"""
pts=lambda p:"M"+"L".join(f"{round(x,1)} {round(y,1)}" for x,y in p)+"Z"
def box(p): X=[a for a,_ in p]; Y=[b for _,b in p]; return min(X),min(Y),max(X),max(Y)
def main():
    man={}
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel="chrome"); g=b.new_page(viewport={"width":2524,"height":1700})
        for n,c in A.items():
            t=(SRC/f"{n}.svg").read_text(encoding="utf8"); g.set_content('<body style="margin:0">'+t); bb=g.evaluate(J)
            body=t[t.index(">")+1:t.rindex("</svg>")]; w0,h0=[int(v) for v in t.split('viewBox="0 0 ')[1].split('"')[0].split()]
            card="s" in c; s,x,y=(c["s"],c["x"],c["y"]) if card else (1,0,0); W,H=CARD if card else (w0,h0); extra=""; bg=""
            if card:
                bg=body.split('fill="')[1][:7]
                from PIL import Image
                im=Image.open(io.BytesIO(g.screenshot(clip=dict(x=0,y=0,width=w0,height=h0)))).convert("RGB")
                for col,x1,x2 in((6,-x/s-5,8),(w0-7,w0-8,(W-x)/s+5)):   # carry the counter on to the edge of the wider canvas
                    if x2-x1<14: continue
                    r=0; runs=[]
                    for yy in range(1,h0+1):
                        if yy==h0 or max(abs(a-b) for a,b in zip(im.getpixel((col,yy)),im.getpixel((col,r))))>12:
                            if yy-r>4: runs.append([r,yy])
                            r=yy
                    runs=[u for u in runs if u[0]>300]
                    for a,b2 in zip(runs,runs[1:]): a[1]=b2[0]=(a[1]+b2[0])/2   # close the soft edges between bands
                    for a,b2 in runs: extra+='<path fill="#%02x%02x%02x" '%im.getpixel((col,int((a+b2)//2)))+f'd="M{x1:.0f} {a}H{x2:.0f}V2600H{x1:.0f}z"/>'
                if y+h0*s<H: extra+=f'<path fill="#1c4026" d="M-9 {h0-3}H{w0+9}V2600H-9z"/>' if "compound" in n else ""
            # which <path> belongs where, by its box
            parts=body.split("<path"); 
            def only(region,teal=None):
                x1,y1,x2,y2=region; out=[parts[0]]
                for i,p in enumerate(parts[1:]):
                    a=bb[i]; hit=a[0]<x2 and a[2]>x1 and a[1]<y2 and a[3]>y1 and not(card and i<2) and (teal is None or (a[4]=='rgb(64, 124, 133)')==teal)
                    e=p.index("/>")+2; out.append(("<path"+p[:e] if hit else "")+p[e:])
                return "".join(out)
            wrap=lambda i,pre="":f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{pre}<g transform="translate({x} {y}) scale({s})">{i}</g></svg>'
            if card: body=parts[0]+"<path"+"<path".join(parts[3:])   # the page supplies the background colour
            back=f'<path fill="{bg}" d="M0 0h{W}v{H}H0z"/>' if card else ""
            holes=patch="";m=dict(w=W,h=H,bg=bg,parts=[]); i=0
            if not card and "face" in c: m["face"]=round((c["face"][1]-c["face"][0])/h0,4)
            fixed=[]
            for p in c["parts"]:
                q={k:p[k] for k in("k","deg","sec","skin") if k in p}; 
                if "turn" in p: q["o"]=[round((p["turn"][0]*s+x)/W*100,2),round((p["turn"][1]*s+y)/H*100,2)]
                if p["k"]!="lid":
                    i+=1; q["n"]=i; nk=p.get("neck",[]); cut=nk+p["cut"]; k=1
                    if card and "chin" in p: k=round(FACE/((p["chin"]-p["top"])*s),3); q["size"]=k
                    tx,ty=p["turn"]; sc=f'translate({tx} {ty}) scale({k}) translate({-tx} {-ty})'
                    art=only(box(cut),True if p.get('only') else False if p.get('skip') else None); cl=f'<mask id="c" maskUnits="userSpaceOnUse" x="-4000" y="-4000" width="13000" height="13000"><path fill="#fff" d="{pts(cut)}"/></mask>'
                    if "erase" in p: art+=f'<path fill="{p["erase"][0]}" d="{pts(p["erase"][1])}"/>'
                    piece=f'<g transform="{sc}">{cl}<g mask="url(#c)">{art}</g></g>'
                    lx,ly=p.get("lap",(0,-14)); hole=[(a+lx,b+ly) for a,b in nk]+p["cut"]; u=p.get("under")
                    if u and not u[1]: patch+=f'<path fill="{u[0]}" d="{pts(hole)}"/>'
                    elif p["k"]!="fix" and not p.get("skip"): holes+=pts(hole)
                    if u and u[1]: patch+=f'<path fill="{u[0]}" d="{pts(u[1])}"/>'
                    fixed.append(piece.replace('id="c"',f'id="c{i}"').replace("url(#c)",f"url(#c{i})"))
                    (OUT/f"{n}-{i}.svg").write_text(wrap(piece),encoding="utf8")
                if "eyes" in p:
                    k=q.get("size",1); tx,ty=p.get("turn",(0,0)); q["eyes"]=[[round(((ex-tx)*k+tx)*s+x,1),round(((ey-ty)*k+ty)*s+y,1),round(rx*k*s,1),round(ry*k*s,1)] for ex,ey,rx,ry in p["eyes"]]
                m["parts"].append(q)
            big=f"M-4000 -4000H9000V9000H-4000z"
            cut=f'<mask id="b" maskUnits="userSpaceOnUse" x="-4000" y="-4000" width="13000" height="13000"><path fill="#fff" d="{big}"/><path d="{holes}"/></mask><g mask="url(#b)">{body}{extra}</g>{patch}' if holes else body
            (OUT/f"{n}-base.svg").write_text(wrap(cut),encoding="utf8")
            (OUT/f"{n}.svg").write_text(wrap(cut+"".join(fixed) if card else body,back),encoding="utf8"); man[n]=m
    (OUT/"live.json").write_text(json.dumps(man),encoding="utf8")
if __name__=="__main__": main()
