"""Make brand/logo-small.svg and logo-small-white.svg from the brand kit logos: the same logo for small sizes.
The emblem is larger next to the name, and details too small to show there are left out.
Run by hand after the logo changes: python src/brand-small.py"""
import re,pathlib
B=pathlib.Path(__file__).parent/"brand"; MIN=1200  # smallest area kept, in logo units
def area(p):  # shoelace over the end points and handles: close enough to sort specks from shapes
    n=[float(x) for x in re.findall(r"-?\d+\.?\d*",p)]; q=list(zip(n[::2],n[1::2]))
    return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1])))/2
for src,out in(("logo.svg","logo-small.svg"),("logo-white.svg","logo-small-white.svg")):
    s=(B/src).read_text(encoding="utf8"); emblem=[]; name=[]; box=[]
    for fill,d in re.findall(r'<path[^>]*?fill="([^"]+)"[^>]*? d="([^"]*)"',s):
        parts=re.findall(r"M[^M]*",d); xs=[float(x) for x in re.findall(r"-?\d+\.?\d*",d)][::2]
        if min(xs)>1300: name.append((fill,d)); box+=[float(x) for x in re.findall(r"-?\d+\.?\d*",d)][1::2]; continue
        keep="".join(p for p in parts if area(p)>=MIN)
        if keep: emblem.append((fill,keep))
    P=lambda L:"".join(f'<path fill="{f}" fill-rule="evenodd" d="{d}"/>' for f,d in L)
    K=.51; X=1365; top,bot=min(box),max(box); dy=945.8/2-(top+bot)/2*K; w=X+(5080-1352)*K
    (B/out).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} 946" role="img" aria-label="Total Care Pharmacy"><title>Total Care Pharmacy</title>{P(emblem)}<g transform="translate({X-1352*K:.1f} {dy:.1f}) scale({K})">{P(name)}</g></svg>',encoding="utf8")
    print(f"{w:.0f}x946",len(emblem),"emblem shapes,",(B/out).stat().st_size,"bytes")
