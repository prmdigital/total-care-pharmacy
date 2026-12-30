"""Make land.svg, the mountains and cedars at the foot of every page. The trees and the snow are the logo's own shapes.
It repeats sideways every 2400 units. Run by hand after the logo changes: python src/patterns/land.py"""
import re,pathlib
D=pathlib.Path(__file__).parent; s=(D.parent/"brand/logo-small.svg").read_text(encoding="utf8")
P=[]
for f,d in re.findall(r'<path fill="(#\w+)"[^>]* d="([^"]+)"',s):
    n=[float(x) for x in re.findall(r"-?\d+\.?\d*",d)]; P.append((f,d,min(n[::2]),min(n[1::2]),max(n[1::2])))
trees=[(d,x) for f,d,x,y,b in P if f=="#1A3F25" and 340<y<370]; snow="".join(d for f,d,x,y,b in P if f=="#FFFFFF" and 320<y<410 and 350<x<770 and b<490)
assert len(trees)==2 and snow.count("M")>=3
right,left=(next(d for d,x in trees if (x>600)==k) for k in (True,False))
RANGE="M150 640L330 470 352 480 432 384 500 446 524 438 648 312 716 388 758 376 850 446 884 452 1090 640Z"
defs=f'<defs><g id="m"><path d="{RANGE}"/><path fill="#c0d2d7" d="{snow}"/></g><path id="a" d="{left}"/><path id="b" d="{right}"/></defs>'
u=lambda i,x,k,base,ref,fill,flip=False: f'<use href="#{i}" fill="{fill}" transform="translate({x} {base}) scale({-k if flip else k} {k}) translate({-ref[0]} {-ref[1]})"/>'
M=(648,640); A=(184,612); B=(1083,615)
out=[u("m",x,k,208,M,"#123a57",fl) for x,k,fl in ((330,.42,1),(850,.36,0),(1580,.40,1),(2120,.37,0))]
out+=[u("m",x,k,212,M,"#2a5f68",fl) for x,k,fl in ((1200,.56,0),(2390,.47,1),(-10,.47,1))]
hill='M0 196C200 176 380 172 600 188S980 206 1200 192 1640 170 1860 184 2240 210 2400 196V240H0Z'
out+=[u(i,x,k,y,r,"#4d7a3b",fl) for i,x,k,y,r,fl in (("a",985,.34,204,A,0),("b",1400,.36,188,B,0),("a",1470,.27,186,A,1),("b",560,.36,190,B,1),("a",640,.28,194,A,0),("a",1880,.36,190,A,0),("b",1965,.27,196,B,0),("b",150,.29,186,B,0))]
(D/"land.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2400 240">{defs}{"".join(out)}<path fill="#375829" d="{hill}"/><path fill="#1a3f25" d="M0 214C260 200 520 204 780 214S1240 226 1500 212 2100 200 2400 214V240H0Z"/></svg>',encoding="utf8")
print((D/"land.svg").stat().st_size,"bytes")
