"""Original line artwork for the site. Lines of water part around smooth stones and meet again (river), and the
same idea turned upright reads as wood grain (grain). Worked out with a formula, not copied from any artwork.
Run: python src/patterns/draw.py   (needs numpy, only when you want to redraw the lines)"""
import pathlib, numpy as np
D=pathlib.Path(__file__).parent
def draw(name,W,H,stones,gap,wave,upright=False,sw=1.6):
    xs=np.linspace(0,W,44 if W>1300 else 32); paths=[]
    for v in np.arange(-150,H+150,gap):
        y=v+wave(xs)
        for cx,cy,r in stones:  # the whole line passes on one side of the stone, bending most beside it
            d=v+wave(cx)-cy; y=y+np.sign(d or 1)*(np.hypot(d,1.25*r)-abs(d))*np.exp(-((xs-cx)/(1.7*r))**2)
        if y.max()<0 or y.min()>H: continue
        p=np.c_[xs,y]; p=p[:,::-1] if upright else p; s=f"M{p[0][0]:.0f} {p[0][1]:.0f}"
        for i in range(len(p)-1):  # a smooth curve through the points
            a,b=p[i],p[i+1]; u=p[max(i-1,0)]; w=p[min(i+2,len(p)-1)]; c=a+(b-u)/6; d=b-(w-a)/6
            s+=f"C{c[0]:.0f} {c[1]:.0f} {d[0]:.0f} {d[1]:.0f} {b[0]:.0f} {b[1]:.0f}"
        paths.append(s)
    w,h=(H,W) if upright else (W,H); c="".join(f'<circle cx="{cy if upright else cx}" cy="{cx if upright else cy}" r="{r*.8:.0f}"/>' for cx,cy,r in stones)
    for tone,col in dict(sand="#c0d2d7",light="#ffffff",warm="#dccaa8").items():
        if tone=="warm" and name!="river": continue  # warm is for the home page hero
        (D/f"{name}-{tone}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="none" stroke="{col}"{" stroke-opacity=\".55\"" if tone=="warm" else ""} stroke-width="{sw}"><path d="{"".join(paths)}"/>{c}</svg>')
draw("river",1600,640,[(1130,250,96),(1370,430,56),(880,470,40),(330,170,48)],25,lambda x:60*np.sin(x/1600*6.9+.4)+18*np.sin(x/190))
draw("grain",1200,900,[(420,300,46),(860,640,30)],26,lambda x:26*np.sin(x/1200*6.3)+9*np.sin(x/140),True)
