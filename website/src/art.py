"""Scenery and icons, drawn from the Total Care logo artwork."""
import re, pathlib
D=pathlib.Path(__file__).parent
P=re.findall(r"<path[^>]*?/>",(D/"logo-mark.svg").read_text(encoding="utf8"))[1:]
V={"#ffffff":"--w","#07213a":"--n","#407c85":"--t","#38592a":"--g","#1c4026":"--f","#d56f2a":"--o","#c0d3d8":"--c"}
def _cv(p): return re.sub(r'fill="(#\w+)"',lambda m:f'style="fill:var({V[m[1]]})"',p)
def _sym(i,vb,ix): return f'<symbol id="{i}" viewBox="{vb}">'+"".join(_cv(P[k]) for k in ix)+"</symbol>"
SPRITE='<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'+_sym("eagle","0 0 1226 386",[k for k in range(50,85) if k not in(55,56)])+_sym("cedars","950 344 238 258",[32])+"</defs></svg>"
def use(i,cls): return f'<svg class="{cls}" aria-hidden="true"><use href="#{i}"/></svg>'
def ridge(peaks,h,fill):
    pts=[]
    for i,(x,y) in enumerate(peaks):
        pts.append((x,y))
        if i<len(peaks)-1:
            x2,y2=peaks[i+1]; pts.append(((x+x2)/2-(y2-y)*.35,max(y,y2)+abs(x2-x)*.26))
    return f'<path fill="{fill}" d="M{peaks[0][0]} {h}L'+" ".join(f"{a:.0f} {b:.0f}" for a,b in pts)+f' {peaks[-1][0]} {h}Z"/>'
HERO=f'''<svg class="scene" viewBox="0 0 1440 460" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
{ridge([(-80,160),(180,90),(420,150),(690,60),(960,110),(1200,10),(1520,90)],460,"#cbd5cd")}{ridge([(-120,230),(90,190),(360,230),(600,170),(860,210),(1090,110),(1330,160),(1560,120)],460,"#9fb1a4")}{ridge([(-100,320),(220,280),(520,315),(780,260),(1010,290),(1260,210),(1540,260)],460,"#5f7d69")}
<path d="M0 364C240 340 420 366 700 358S1200 340 1440 360V460H0Z" fill="#407c85"/><path d="M90 394h250M480 408h330M960 388h210" stroke="#c0d3d8" stroke-width="3" stroke-linecap="round" opacity=".7"/></svg>'''
STRIP=f'''<svg class="strip" viewBox="0 0 1440 180" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{ridge([(-80,90),(200,40),(480,95),(760,30),(1040,85),(1290,20),(1540,70)],180,"#cbd5cd")}{ridge([(-80,130),(130,85),(420,140),(690,90),(980,135),(1230,80),(1540,120)],180,"#9fb1a4")}<path d="M0 158C300 128 600 168 900 148S1300 138 1440 154V181H0Z" fill="VAR"/></svg>'''
IC=dict(pill='<path d="m10.5 20.5 10-10a4.95 4.95 0 1 0-7-7l-10 10a4.95 4.95 0 1 0 7 7ZM8.5 8.5l7 7"/>',
truck='<path d="M14 18V6a1 1 0 0 0-1-1H3a1 1 0 0 0-1 1v11a1 1 0 0 0 1 1h2M15 18H9M19 18h2a1 1 0 0 0 1-1v-3.6a1 1 0 0 0-.2-.6l-3.5-4.4a1 1 0 0 0-.8-.4H14"/><circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/>',
swap='<path d="M8 3 4 7l4 4M4 7h16M16 21l4-4-4-4M20 17H4"/>',repeat='<path d="m17 2 4 4-4 4M3 11v-1a4 4 0 0 1 4-4h14M7 22l-4-4 4-4M21 13v1a4 4 0 0 1-4 4H3"/>',
phone='<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.600-3.100 19.500 19.500 0 0 1-6-6 19.800 19.800 0 0 1-3.100-8.600A2 2 0 0 1 4.100 2h3a2 2 0 0 1 2 1.700c.1 1 .4 1.900.7 2.800a2 2 0 0 1-.5 2.100L8.100 9.900a16 16 0 0 0 6 6l1.300-1.300a2 2 0 0 1 2.100-.4c.9.3 1.800.6 2.800.7a2 2 0 0 1 1.700 2Z"/>',
chat='<path d="M21 11.500a8.400 8.400 0 0 1-12.300 7.400L3 21l2.100-5.700A8.400 8.400 0 1 1 21 11.500Z"/>',pack='<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 12h18M9 4v16M15 4v16"/>',
shot='<path d="m18 2 4 4M17 7l3-3M19 9 8.700 19.300c-1 1-2.500 1-3.400 0l-.6-.6c-1-1-1-2.500 0-3.400L15 5M9 11l4 4M5 19l-3 3M14 4l6 6"/>',
heart='<path d="M19 14c1.500-1.500 3-3.200 3-5.500A5.500 5.500 0 0 0 16.500 3c-1.800 0-3 .5-4.500 2-1.500-1.500-2.700-2-4.500-2A5.500 5.500 0 0 0 2 8.500c0 2.300 1.500 4 3 5.500l7 7Z"/>',
arrow='<path d="M5 12h14M13 6l6 6-6 6"/>',menu='<path d="M4 7h16M4 12h16M4 17h16"/>',close='<path d="M6 6l12 12M18 6 6 18"/>',down='<path d="m6 9 6 6 6-6"/>',
pin='<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',clock='<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',file='<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8ZM14 2v6h6M8 13h8M8 17h5"/>',
flask='<path d="M9 3h6M10 3v6L4.500 18.500A1.700 1.700 0 0 0 6 21h12a1.700 1.700 0 0 0 1.500-2.500L14 9V3M7.500 15h9"/>',gauge='<path d="M22 12h-4l-3 8L9 4l-3 8H2"/>',
nosmoke='<path d="m3 3 18 18M12 13H3v4h13M18 13h3v4M18 9c0-2-1-2-1-4M21 9c0-3-1-3-1-5"/>',home='<path d="m3 11 9-8 9 8M5 10v10h14V10M10 20v-6h4v6"/>',box='<path d="m21 8-9-5-9 5v8l9 5 9-5ZM3 8l9 5 9-5M12 13v8"/>',
recycle='<path d="M4 4v6h6M20 20v-6h-6M20 10a8 8 0 0 0-14-3L4 10M4 14a8 8 0 0 0 14 3l2-3"/>',shield='<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10ZM9 12l2 2 4-4"/>',plus='<path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6Z"/>',
plane='<path d="M22 2 11 13M22 2l-7 20-4-9-9-4Z"/>',check='<path d="m5 12 5 5L20 7"/>',card='<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20M6 15h4"/>',cal='<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M3 10h18M8 2v4M16 2v4"/>',help='<path d="M9 9a3 3 0 1 1 4.500 2.600c-1 .6-1.500 1.200-1.500 2.400M12 17.500v.1"/><circle cx="12" cy="12" r="10"/>')
def ic(n,z=24): return f'<svg class="ic" width="{z}" height="{z}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{IC[n]}</svg>'
