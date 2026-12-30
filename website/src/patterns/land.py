"""Make land.svg, the mountains and cedars at the foot of every page. The snow is the logo's own shape. The cedars
are drawn one by one in the logo's style and each is rooted in the hill, so none can float.
It repeats sideways every 2400 units. Run by hand after the logo changes: python src/patterns/land.py"""
import re,pathlib,random
D=pathlib.Path(__file__).parent; s=(D.parent/"brand/logo-small.svg").read_text(encoding="utf8")
P=[]
for f,d in re.findall(r'<path fill="(#\w+)"[^>]* d="([^"]+)"',s):
    n=[float(x) for x in re.findall(r"-?\d+\.?\d*",d)]; P.append((f,d,min(n[::2]),min(n[1::2]),max(n[1::2])))
snow="".join(d for f,d,x,y,b in P if f=="#FFFFFF" and 320<y<410 and 350<x<770 and b<490)
assert snow.count("M")>=3
RANGE="M150 640L330 470 352 480 432 384 500 446 524 438 648 312 716 388 758 376 850 446 884 452 1090 640Z"
defs=f'<defs><g id="m"><path d="{RANGE}"/><path fill="#c0d2d7" d="{snow}"/></g></defs>'
u=lambda i,x,k,base,ref,fill,flip=False: f'<use href="#{i}" fill="{fill}" transform="translate({x} {base}) scale({-k if flip else k} {k}) translate({-ref[0]} {-ref[1]})"/>'
M=(648,640)
out=[u("m",x,k,208,M,"#123a57",fl) for x,k,fl in ((330,.42,1),(850,.36,0),(1580,.40,1),(2120,.37,0))]
out+=[u("m",x,k,212,M,"#2a5f68",fl) for x,k,fl in ((1200,.56,0),(2390,.47,1),(-10,.47,1))]
HILL=[(0,196),(200,176),(380,172),(600,188),(820,204),(980,206),(1200,192),(1420,178),(1640,170),(1860,184),(2080,198),(2240,210),(2400,196)]
hill="M0 196"+"".join("C"+" ".join(f"{x} {y}" for x,y in HILL[i:i+3]) for i in range(1,13,3))+"V240H0Z"
def ground(x):  # height of the hill at x
    x%=2400; q=HILL[3*int(x//600):][:4]; a,b=0,1
    for _ in range(30):
        t=(a+b)/2; f=lambda k:(1-t)**3*q[0][k]+3*(1-t)**2*t*q[1][k]+3*(1-t)*t*t*q[2][k]+t**3*q[3][k]
        a,b=(t,b) if f(0)<x else (a,t)
    return f(1)
R=random.Random(7)
def cedar(x,h):  # one jagged cedar, its lowest boughs and trunk behind the crest of the hill
    g=ground(x)+h*.07; top=g-h; n=max(5,round(h/11)); w=h*.2; side=[]
    for s in (1,-1):
        pts=[]
        for i in range(1,n+1):
            y=top+h*(.05+.95*i/n); r=w*(i/n)**.85*R.uniform(.88,1.12)
            pts+=[(x+s*r,y+h*.012),(x+s*r*.5,y-h*.012)]
        side.append(pts)
    return "M%.0f %.0f"%(x,top)+"".join("L%.1f %.1f"%p for p in side[0]+side[1][::-1])+"Z"
# groves: middle, how wide, how many, tallest. Tall in the middle, small at the edges, a darker row standing behind.
back,front="",""
for cx,wide,n,tall in ((170,190,9,84),(600,150,7,92),(1010,120,5,70),(1470,200,9,96),(1935,160,7,86),(2290,90,4,62)):
    for row in (0,1):
        m=n-row*2 if n>5 else n-row
        for i in range(m):
            t=(i+.5)/m*2-1; x=cx+t*wide/2+R.uniform(-5,5)+(0 if row else 6); h=tall*(1-.5*abs(t)**1.6)*R.uniform(.8,1.06)*(1 if row==0 else .8)
            if row: front+=cedar(x,h)
            else: back+=cedar(x,h)
out+=[f'<path fill="#2c5638" d="{back}"/>',f'<path fill="#46743a" d="{front}"/>']
(D/"land.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2400 240">{defs}{"".join(out)}<path fill="#375829" d="{hill}"/><path fill="#1a3f25" d="M0 214C260 200 520 204 780 214S1240 226 1500 212 2100 200 2400 214V240H0Z"/></svg>',encoding="utf8")
print((D/"land.svg").stat().st_size,"bytes")
