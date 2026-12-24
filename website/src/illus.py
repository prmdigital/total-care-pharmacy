"""Original illustrations in the Total Care colours. Each scene is 480 x 360. ILLUS maps a name to an SVG file."""
import re
from art import P
W,N,T,G,F,O,C="#fff","#07213a","#407c85","#38592a","#1c4026","#d56f2a","#c0d3d8"
CR,MI,SA,S2,PE,DK="#f1f0e8","#e6eae3","#9fb1a4","#cbd5cd","#e9a878","#5f7d69"
SK=dict(a="#8a5637",b="#c68b62",c="#e3b18c",d="#6b4129"); H1,H2,H3="#1f1b22","#5a3825","#b4bcbc"
def r(x,y,w,h,f,rx=0,x2=""): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" {x2}/>'
def c(x,y,q,f,x2=""): return f'<circle cx="{x}" cy="{y}" r="{q}" fill="{f}" {x2}/>'
def p(d,f="none",x2=""): return f'<path d="{d}" fill="{f}" {x2}/>'
def l(d,s,w=4,x2=""): return f'<path d="{d}" fill="none" stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {x2}/>'
def g(x,y,b,s=1,rot=0,flip=False): return f'<g transform="translate({x} {y}) rotate({rot}) scale({-s if flip else s} {s})">{b}</g>'
def eagle(x,y,w,light=False):
    k={"#07213a":CR if light else N,"#ffffff":F if light else W}
    return g(x,y,re.sub(r'fill="(#\w+)"',lambda m:f'fill="{k.get(m[1],m[1])}"',"".join(P[i] for i in range(50,85) if i not in(55,56))),w/1226)
def tree(x,y,s=1,f=F): return g(x,y,r(-3,-10,6,14,H2)+p("M0 -86 14 -58H7L20 -34H10L25 -8H-25L-10 -34H-20L-7 -58H-14Z",f),s)
def hills(y=230): return p(f"M-10 {y+50}L70 {y-60} 130 {y} 215 {y-95} 310 {y+5} 385 {y-65} 500 {y+30}V360H-10Z",S2)+p(f"M-10 {y+60}L50 {y} 120 {y+45} 200 {y-15} 290 {y+45} 350 {y+5} 500 {y+60}V360H-10Z",SA)
def bg(f=MI,sun=(360,110,62),h=None): return r(0,0,480,360,f)+(c(*sun,PE) if sun else "")+(hills(h) if h else "")
def table(y=288,f=DK): return r(0,y,480,360-y,f)+r(0,y,480,9,F)
def shadow(x,y,w): return f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="7" fill="{N}" opacity=".16"/>'
def cross(x,y,z,f=W): a=z/3; return p(f"M{x-a/2} {y-z/2}h{a}v{a}h{a}v{a}h{-a}v{a}h{-a}v{-a}h{-a}v{-a}h{a}Z",f)
def bottle(x,y,s=1,f=O): return g(x,y,r(-22,-62,44,62,f,6)+r(-25,-80,50,19,W,4)+l("M-15 -76v11M-5 -76v11M5 -76v11M15 -76v11",S2,2)+r(-22,-47,44,32,W)+r(-16,-41,20,5,T,2)+r(-16,-32,31,4,S2,2)+r(-16,-25,25,4,S2,2),s)
def jar(x,y,s=1,f=T): return g(x,y,r(-20,-46,40,46,f,7)+r(-22,-56,44,13,N,3)+r(-13,-34,26,20,CR,2),s)
def bag(x,y,s=1): return g(x,y,p("M-32 -78H32L36 0H-36Z",CR)+p("M-32 -78H32L33 -62H-33Z",S2)+c(0,-32,16,F)+cross(0,-32,18),s)
def capsule(x,y,s=1,a=O,b=W,rot=0): return g(x,y,p("M0 -9H-14A9 9 0 0 0 -14 9H0Z",a)+p("M0 -9H14A9 9 0 0 1 14 9H0Z",b),s,rot)
def plant(x,y,s=1): return g(x,y,"".join(p(f"M0 -34Q{a} {b} {d} {e}Q{a/3} {b+18} 0 -34Z",k) for a,b,d,e,k in((-34,-50,-36,-92,G),(34,-50,38,-88,DK),(-8,-74,2,-112,F),(-40,-34,-54,-56,DK),(42,-36,54,-58,G)))+p("M-22 -36H22L16 0H-16Z",O),s)
def syringe(x,y,s=1,rot=0): return g(x,y,r(-34,-10,68,20,W,3)+r(-6,-10,40,20,C,3)+l("M-22 -10v8M-12 -10v8M-2 -10v8M8 -10v8M18 -10v8",T,2)+r(-58,-4,26,8,SA)+r(-64,-13,8,26,N,3)+r(34,-5,9,10,N,2)+l("M43 0H72",N,2.5),s,rot)
def clip(x,y,s=1,ticks=4): return g(x,y,r(-44,-62,88,124,F,6)+r(-37,-52,74,106,W,2)+r(-16,-68,32,14,SA,4)+"".join(l(f"M-28 {-32+i*22}l5 5 9 -10",O,3.5)+r(-6,-34+i*22,34,6,S2,3) for i in range(ticks)),s)
def shelf(y,items="bjBjb",x=30,w=420): 
    o=r(x,y,w,8,F,2); n=len(items)
    for i,k in enumerate(items):
        X=x+w*(i+.5)/n; o+={"b":bottle(X,y,.62),"B":bottle(X,y,.62,T),"j":jar(X,y,.8,DK),"o":jar(X,y,.8,PE),"x":r(X-20,y-36,40,36,C,2)+cross(X,y-18,17,T),"X":r(X-16,y-48,32,48,PE,2)+r(X-16,y-32,32,10,W),"p":plant(X,y,.45)," ":""}[k]
    return o
def person(x,y,s=1,skin="b",hair=H1,hs="short",top=T,coat=False,look=0,front="",back="",glasses=False,flip=False,smile=True):
    k=SK[skin]; b=back
    if hs=="long": b+=p("M-32 -4C-36 -46 36 -46 32 -4C33 24 38 44 34 62H-34C-38 44 -33 24 -32 -4Z",hair)
    if hs=="braid": b+=p("M-31 -4C-34 -44 34 -44 31 -4L24 12H-24Z",hair)
    if hs=="bun": b+=c(0,-41,13,hair)
    if hs=="scarf": b+=p("M-36 0C-38 -48 38 -48 36 0C36 28 46 50 44 74H-44C-46 50 -36 28 -36 0Z",hair)
    if hs=="curly": b+="".join(c(a,d,q,hair) for a,d,q in((-26,-14,15),(26,-14,15),(-16,-30,16),(16,-30,16),(0,-36,16),(-30,4,11),(30,4,11)))
    b+=r(-11,18,22,36,k,8)+p("M-11 32Q0 44 11 32V40Q0 50 -11 40Z",N,'opacity=".12"')
    b+=p("M-60 240V94C-60 64 -38 52 -13 47Q0 58 13 47C38 52 60 64 60 94V240Z",W if coat else top)
    if coat: b+=p("M-13 47Q0 58 13 47L20 52 0 122-20 52Z",top)+p("M-13 47-24 51-21 84 0 122Z",MI)+p("M13 47 24 51 21 84 0 122Z",MI)+l("M0 122V240",S2,2.5)+r(24,104,24,17,F,2)+cross(36,112.5,11)
    if hs=="scarf": b+=p("M-28 26C-14 40 14 40 28 26L34 58Q0 78 -34 58Z",hair)
    if hs!="scarf": b+=c(-27,2,6,k)+c(27,2,6,k)
    b+=f'<ellipse rx="27" ry="31" fill="{k}"/>'
    b+={"short":p("M-29 1C-34 -30 -16 -40 3 -38C25 -38 33 -22 29 1C26 -10 22 -17 10 -18C-6 -16 -20 -20 -29 1Z",hair),"bun":p("M-29 1C-33 -28 -18 -37 0 -37S33 -28 29 1C24 -14 14 -21 0 -21S-24 -14 -29 1Z",hair),
     "long":p("M-29 4C-32 -30 -16 -37 0 -37S32 -30 29 4C24 -12 12 -20 -8 -22C-16 -18 -26 -10 -29 4Z",hair),"braid":p("M-29 4C-32 -30 -16 -37 0 -37S32 -30 29 4C26 -12 14 -20 0 -24C-14 -20 -26 -12 -29 4Z",hair)+"".join(f'<ellipse cx="{31+(i%2)*2}" cy="{24+i*15}" rx="8" ry="10" fill="{hair}"/>' for i in range(5))+r(27,92,11,6,O,2),
     "curly":"".join(c(a,d,q,hair) for a,d,q in((-20,-22,10),(-7,-27,11),(8,-27,11),(21,-21,10))),"scarf":p("M-30 4C-34 -34 -16 -39 0 -39S34 -34 30 4C28 -16 16 -25 0 -25S-28 -16 -30 4Z",hair),
     "cap":p("M-29 -8C-29 -46 29 -46 29 -8Z",hair)+p("M-30 -12H34Q48 -10 50 -3H-30Z",hair)+c(2,-25,8,W)+cross(2,-25,9,F),
     "bald":p("M-29 4C-30 -8 -28 -14 -25 -16L-24 2ZM29 4C30 -8 28 -14 25 -16L24 2Z",hair)}[hs]
    L=look; b+=c(-10+L,1,2.9,N)+c(10+L,1,2.9,N)+l(f"M{-15+L} -8q5 -4 10 -1M{5+L} -9q5 -3 10 1",hair if hs not in("scarf","cap","bald") else H1,2.4)+l(f"M{L*1.3} 3q3 5 -1 7",N,1.8,'opacity=".35"')
    b+=l(f"M{-8+L} 15q8 7 16 0" if smile else f"M{-6+L} 18q6 -3 12 0",N,2.4)+c(-17+L,11,5,O,'opacity=".22"')+c(17+L,11,5,O,'opacity=".22"')
    if glasses: b+=f'<g fill="none" stroke="{N}" stroke-width="2.200"><circle cx="{-10+L}" cy="1" r="8.500"/><circle cx="{10+L}" cy="1" r="8.500"/><path d="M{-1.5+L} 0h3"/></g>'
    return g(x,y,b+front,s,0,flip)
def arm(d,col,hx,hy,skin="b",w=23,edge=""): return (l(d,edge,w+3) if edge else "")+l(d,col,w)+c(hx,hy,11,SK[skin])
def bubble(x,y,w,h,f,b,tail="l"): 
    t=f"M{x+22} {y+h-2}l-6 22 28 -22Z" if tail=="l" else f"M{x+w-22} {y+h-2}l6 22 -28 -22Z"
    return r(x,y,w,h,f,16)+p(t,f)+b
def heart(x,y,s=1,f=O): return g(x,y,p("M0 22C-34 0 -28 -26 -12 -26C-5 -26 -1 -21 0 -16C1 -21 5 -26 12 -26C28 -26 34 0 0 22Z",f),s)
def pillrow(x,y,n=4): return "".join(c(x+i*13,y,4.5,(O,T,PE,G)[i%4]) for i in range(n))
def clock(x,y,q): return c(x,y,q,W)+f'<circle cx="{x}" cy="{y}" r="{q}" fill="none" stroke="{F}" stroke-width="5"/>'+l(f"M{x} {y-q*.55}V{y}l{q*.4} {q*.25}",N,4)

I={}
# --- services
van=r(-118,-104,150,92,W,8)+p("M32 -84H72L104 -48V-12H32Z",W)+p("M42 -74H67L90 -48H42Z",C)+r(-118,-34,222,12,F)+r(-118,-12,222,8,N,3)+eagle(-104,-86,122)+c(-72,-4,20,N)+c(-72,-4,9,S2)+c(62,-4,20,N)+c(62,-4,9,S2)+r(97,-46,8,10,PE,2)
I["prescription-delivery"]=bg("#d3e2e4",(92,84,44),200)+r(0,284,480,76,DK)+l("M20 326H90M140 326H210M260 326H330M380 326H450",CR,5)+tree(24,288,.9)+tree(452,288,1.15)+shadow(180,302,125)+g(178,294,van,1.12)+g(0,0,person(382,176,.95,"a",F,"cap",O,look=-3,front=arm("M-48 82Q-74 122 -40 138",O,-38,138,"a",edge="#b95c20")+g(-8,170,bag(0,0,.95))+arm("M48 82Q66 134 26 146",O,24,146,"a",edge="#b95c20")))
cols=[O,T,PE,G]
I["blister-packs"]=bg(C,None)+c(80,70,34,PE)+"".join(l(f"M{80+46*a} {70+46*b}L{80+58*a} {70+58*b}",PE,5) for a,b in((1,0),(0,1),(-1,0),(0,-1),(.7,.7),(-.7,.7),(.7,-.7),(-.7,-.7)))+p("M420 38A34 34 0 1 0 446 92A40 40 0 0 1 420 38Z",N)+table(300)+g(240,176,r(-128,-122,256,250,F,12)+r(-120,-114,240,234,W,8)+r(-120,-114,240,28,T,8)+"".join(r(-108+i*33,-105,20,8,C,3) for i in range(7))+"".join(r(-111+i*32.5,-78+j*48,27,40,MI,8)+(c(-97.5+i*32.5,-64+j*48,6,cols[(i+j)%4])+capsule(-97.5+i*32.5,-49+j*48,.55,cols[(j+1)%4],CR) if i*1+j*7>3 else l(f"M{-105+i*32.5} {-58+j*48}l6 6 11 -12",DK,3)) for i in range(7) for j in range(4)),1,-4)+g(420,300,p("M-24 -76H24L19 0H-19Z",W,'opacity=".75"')+p("M-22 -48H22L19 0H-19Z",T,'opacity=".45"'))
I["prescription-renewals"]=bg(S2,None)+shelf(80,"bXj oB",40,400)+table(290)+shadow(240,292,60)+bottle(240,290,1.75)+l("M132 214A112 112 0 0 1 196 122",F,12)+p("M184 104 222 112 198 142Z",F)+l("M348 196A112 112 0 0 1 292 278",O,12)+p("M306 296 266 288 290 260Z",O)+g(82,238,r(-40,-44,80,92,W,6)+r(-40,-44,80,22,O,6)+"".join(r(-31+a*17,-14+b*17,11,11,T if (a,b)==(2,1) else S2,2) for a in range(4) for b in range(3)))+capsule(394,276,1.2,O,W,-14)+capsule(430,282,1.2,T,W,10)
def two(a,b,mid,back,ty=276): return back+a+b+table(ty)+mid
I["medication-reviews"]=two(person(130,130,1,"c",H1,"bun",T,True,look=4),person(352,132,1,"a",H3,"short",O,look=-4,glasses=True),g(0,0,arm("M170 250Q200 282 214 288",W,216,288,"c",edge=S2)+g(244,306,clip(0,0,.72),1,-8)+arm("M400 246Q392 296 330 300",O,328,300,"a",edge="#b95c20")+bottle(412,330,.8)+bottle(82,326,.8,T)),bg(C,(244,84,46))+bubble(196,36,92,52,W,l("M212 54h60M212 68h40",T,5)))
I["compounding"]=bg("#d3e2e4",None)+shelf(104,"job Bj",20,440)+table(284)+shadow(190,290,90)+g(188,288,l("M34 -108 86 -196",S2,24)+c(88,-198,15,S2)+p("M-86 -112H86C84 -44 52 -14 34 -12V0H-34V-12C-52 -14 -84 -44 -86 -112Z",T)+r(-94,-122,188,20,F,10)+p("M-60 -84C-54 -52 -38 -36 -24 -28",'none',f'stroke="{C}" stroke-width="7" stroke-linecap="round" opacity=".6"'))+g(350,288,p("M-14 -124V-70L-48 -10Q-50 0 -40 0H40Q50 0 48 -10L14 -70V-124Z",W,'opacity=".85"')+p("M-34 -36H34L48 -10Q50 0 40 0H-40Q-50 0 -48 -10Z",O)+r(-20,-132,40,11,SA,4)+c(-12,-18,5,PE)+c(10,-24,4,PE)+c(4,-52,4,PE))+g(434,288,r(-24,-32,48,32,CR,6)+r(-27,-42,54,14,N,4))
I["minor-ailments"]=two(person(134,142,1,"d",H1,"curly",G,look=4,smile=False,front=arm("M48 86Q74 74 40 34",G,34,30,"d",edge=F)),person(350,136,1,"b",H1,"short",T,True,look=-4,glasses=True,front=arm("M-46 88Q-92 120 -66 74",W,-68,68,"b",edge=S2)),jar(240,292,1.1,O)+r(300,266,48,26,W,3)+cross(324,279,16,O)+bottle(196,292,.6,T),bg(PE,None)+bubble(28,26,82,54,W,l("M46 46h46M46 60h28",O,5),"r")+bubble(388,26,70,60,W,cross(423,56,32,T)))
I["blood-pressure-checks"]=two(person(150,130,1.05,"b",H3,"bun",O,look=4),"",arm("M196 224Q250 292 300 282",O,304,281,"b",28,edge="#b95c20")+g(238,268,r(-28,-23,56,46,N,8)+r(-28,-7,56,14,T),1,14)+l("M256 292C280 330 330 334 352 312",N,5)+g(384,292,r(-52,-92,104,96,W,10)+r(-42,-82,84,58,F,6)+f'<text x="0" y="-54" font-family="Arial,sans-serif" font-weight="700" font-size="27" fill="{W}" text-anchor="middle">118</text><text x="0" y="-31" font-family="Arial,sans-serif" font-weight="700" font-size="20" fill="{PE}" text-anchor="middle">76</text>'+c(-22,-10,7,O)+c(22,-10,7,S2)),bg(C,None)+heart(372,92,2.1)+l("M318 92H352L362 72 376 116 388 84 394 92H430",W,6))
I["quit-smoking"]=bg("#d3e2e4",(382,96,56),216)+table(290)+g(150,200,r(-86,-86,172,172,W,10)+r(-86,-86,172,36,F,10)+c(-50,-86,8,S2)+c(50,-86,8,S2)+"".join((l(f"M{-68+a*36} {-26+b*38}l8 8 14 -16",O,5) if a+b*4<9 else r(-66+a*36,-34+b*38,24,24,MI,4)) for a in range(4) for b in range(3)))+g(322,268,r(-66,-12,46,24,W,3)+r(-66,-12,22,24,PE,3)+p("M-20 -12l8 7 -6 6 8 11H-20Z",W),1,-12)+g(368,274,r(-6,-12,52,24,W,3)+r(40,-12,8,24,N)+p("M-6 -12l-8 9 7 5 -7 10H-6Z",W),1,18)+g(414,216,r(-26,-26,52,52,PE,12)+r(-14,-14,28,28,CR,7),1,12)+g(312,190,r(-34,-22,68,44,T,6)+r(-24,-12,48,8,C,3)+"".join(c(-18+i*12,10,4.5,W) for i in range(4)),1,-6)
I["home-monitoring"]=bg(S2,None)+g(92,96,r(-58,-62,116,124,W,4)+r(-50,-54,100,108,C)+p("M-50 54V22L-18 -20 10 18 30 -6 50 20V54Z",SA)+c(24,-28,11,PE)+l("M0 -54V54M-50 0H50",W,5))+plant(430,300,1.15)+r(0,300,480,60,DK)+p("M150 300V176Q150 142 186 142H306Q342 142 342 176V300Z",F)+person(246,146,.92,"c",H1,"long",T,look=-2)+r(132,214,44,88,G,18)+r(316,214,44,88,G,18)+arm("M202 230Q196 268 230 266",T,232,266,"c",21,edge=F)+arm("M292 230Q298 272 262 268",T,260,268,"c",21,edge=F)+g(246,256,r(-21,-34,42,66,N,7)+r(-16,-28,32,54,W,3)+l("M-12 0H-5L-1 -11 5 10 8 0H12",O,3))+r(178,284,136,30,G,8)+g(66,302,r(-34,-6,68,8,H2)+r(-28,2,6,30,H2)+r(22,2,6,30,H2)+r(-26,-42,52,36,W,6)+r(-19,-36,38,19,F,3)+c(0,-11,4,O))
I["medical-supplies"]=bg("#d3e2e4",None)+shelf(92,"xXojxb",24,432)+r(0,298,480,62,S2)+shadow(196,320,112)+g(196,318,f'<g fill="none" stroke="{N}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"><path d="M-62 -178V-72H48L74 -16H98"/><path d="M-62 -178H-84"/><path d="M-40 -110H40"/></g>'+r(-66,-166,22,82,T,8)+r(-60,-86,112,20,T,8)+f'<circle cx="-30" cy="-46" r="46" fill="none" stroke="{F}" stroke-width="9"/>'+c(-30,-46,8,F)+l("M-30 -92V0M-76 -46H16M-62 -78 2 -14M-62 -14 2 -78",SA,2.5)+f'<circle cx="58" cy="-14" r="13" fill="none" stroke="{F}" stroke-width="7"/>')+g(352,318,l("M0 0V-150Q0 -176 24 -176Q42 -176 42 -158",H2,10)+r(-7,-8,14,10,N,3))+g(424,318,r(-32,-60,64,60,O,5)+r(-32,-60,64,14,PE,5)+cross(0,-22,26))
I["medication-return"]=bg(C,None)+r(0,298,480,62,DK)+shadow(310,308,92)+g(310,306,r(-76,-170,152,170,F,12)+r(-86,-186,172,28,G,10)+r(-46,-146,92,18,N,8)+l("M-18 -66A26 26 0 0 1 20 -80M26 -56A26 26 0 0 1 -12 -36",W,8)+p("M12 -96 36 -80 12 -66Z",W)+p("M-4 -52 -28 -36 -4 -20Z",W))+g(292,94,bottle(0,0,.9)+"",1,24)+capsule(352,52,1.1,T,W,38)+capsule(258,38,1,O,W,-30)+person(110,140,1,"a",H1,"short",O,look=5,front=arm("M46 84Q104 84 132 24",O,136,18,"a",edge="#b95c20"))+r(40,298,150,62,DK)+bag(196,318,.8)
I["flu-and-routine-vaccines"]=bg(S2,(240,86,60))+person(150,132,1.05,"c",H1,"scarf",T,True,look=5)+person(346,140,1.05,"a",H1,"braid",O,look=-5,flip=False)+p("M286 222Q284 206 300 198L318 236 290 250Z",SK["a"])+r(286,218,26,17,W,3,'transform="rotate(-12 299 226)"')+arm("M200 230Q222 266 240 240",W,243,236,"c",24,edge=S2)+syringe(256,230,.62,-6)+table(310)+jar(56,310,.9,T)+r(396,284,48,26,W,3)+cross(420,297,16,O)
I["publicly-funded-vaccines"]=bg("#d3e2e4",None,226)+person(112,176,.95,"a",H3,"bun",O,look=2,glasses=True)+person(368,172,.95,"b",H1,"short",T,look=-2)+person(300,228,.72,"b",H1,"braid",PE)+person(186,222,.74,"d",H1,"curly",G)+g(240,122,p("M0 -92L72 -66V-6C72 44 34 74 0 90C-34 74 -72 44 -72 -6V-66Z",F)+p("M0 -76L58 -55V-6C58 34 28 58 0 72Z",G)+l("M-30 0l22 24 40 -48",W,14))+r(0,336,480,24,DK)
vial=lambda x,y,f,s=1:g(x,y,r(-20,-66,40,66,W,6)+r(-20,-36,40,36,f,6)+r(-13,-78,26,14,SA,2)+r(-16,-90,32,14,N,4)+r(-20,-44,40,20,CR)+r(-13,-37,24,5,T,2),s)
I["private-vaccines"]=bg(C,(240,120,86))+table(286)+shadow(200,292,120)+vial(110,288,O,1.35)+vial(180,288,T,1.35)+vial(250,288,PE,1.35)+syringe(238,92,1.5,-14)+g(376,218,r(-58,-76,116,146,W,8,)+r(-58,-76,116,34,F,8)+cross(0,-59,20)+"".join(l(f"M-42 {-18+i*24}l6 6 10 -12",O,4)+r(-18,-20+i*24,58,7,S2,3) for i in range(4)),1,6)
I["travel-health"]=bg(C,(112,96,54),226)+l("M40 190C130 60 250 40 340 74",W,4,'stroke-dasharray="3 13"')+g(370,78,p("M-56 0C-56 -11 -30 -13 4 -13H34L52 -34H64L56 0Q54 10 36 10H-30Q-56 10 -56 0Z",W)+p("M-6 0H24L-14 38H-28Z",T)+p("M-2 -12H18L2 -34H-8Z",T)+"".join(c(-30+i*13,-3,3.2,N) for i in range(5)),1.1,-14)+r(0,300,480,60,DK)+shadow(178,312,82)+g(178,310,l("M-22 -146V-172H22V-146",N,8)+r(-74,-146,148,140,O,14)+r(-74,-112,148,10,PE)+r(-74,-46,148,10,PE)+c(-46,-2,8,N)+c(46,-2,8,N)+r(-24,-92,48,34,W,4)+cross(0,-75,22,O))+g(322,262,r(-36,-50,72,100,F,6)+f'<circle cy="-8" r="20" fill="none" stroke="{PE}" stroke-width="3"/>'+l("M-20 -8H20M0 -28V12M-14 -22Q0 -12 14 -22M-14 6Q0 -4 14 6",PE,2.5)+r(-20,26,40,6,PE,3),1,10)+g(412,310,r(-36,-50,72,50,W,8)+l("M-14 -50V-60H14V-50",W,6)+cross(0,-25,28,O))
I["opioid-agonist-treatment"]=two(person(122,132,1.05,"a",H1,"long",T,True,look=5),person(360,136,1.05,"c",H2,"short",G,look=-5,front=p("M-27 6C-24 42 24 42 27 6C19 15 10 11 -3 11C-14 11 -21 14 -27 6Z",H2)+l("M-12 19q8 7 16 0",W,3)),arm("M174 246Q206 280 226 262",W,228,260,"a",edge=S2)+g(243,276,p("M-13 -34H13L10 0H-10Z",CR)+p("M-12 -20H12L10 0H-10Z",PE))+arm("M308 250Q290 284 264 266",G,261,264,"c",edge=F)+plant(440,300,.7)+r(40,268,40,24,W,3)+cross(60,280,15,O),bg(PE,None)+heart(240,96,1.8,W)+heart(240,96,1.1,O))
# --- pages
def store():
    o=r(40,96,400,214,CR)+r(30,78,420,22,N,3)+r(52,106,376,52,F)+eagle(70,112,126,True)
    o+=cross(400,132,30,W)+r(212,122,150,9,CR,4)+r(212,139,94,7,SA,3)
    o+="".join(p(f"M{52+i*47} 158h47v20a23.500 16 0 0 1-47 0Z",O if i%2 else W) for i in range(8))
    o+=r(60,200,150,100,C)+r(270,200,150,100,C)+r(60,200,150,100,"none",0,f'stroke="{N}" stroke-width="5"')+r(270,200,150,100,"none",0,f'stroke="{N}" stroke-width="5"')+r(218,196,44,114,T)+r(224,204,32,62,C)+c(255,284,3.5,PE)
    return o+bottle(88,298,.75)+jar(124,298,1,DK)+bottle(158,298,.75,T)+r(178,268,24,30,PE)+person(346,248,.55,"b",H1,"short",T,True)+r(268,298,154,6,N)
I["storefront"]=bg(C,(392,58,34),150)+store()+r(0,310,480,50,S2)+r(0,310,480,6,SA)+tree(16,312,1.2)+tree(464,312,1.3)
I["counter"]=bg(S2,None)+shelf(74,"bjXBox",20,440)+shelf(148,"oBjbXj",20,440)+person(160,152,1.12,"b",H1,"bun",T,True,look=5)+person(372,166,1.08,"a",H3,"short",O,look=-5,glasses=True)+table(292)+arm("M214 258Q236 292 254 284",W,256,284,"b",26,edge=S2)+arm("M318 268Q306 300 292 292",O,290,292,"a",25,edge="#b95c20")+bag(272,296,.72)+plant(52,294,.75)
I["team"]=bg("#d3e2e4",(240,110,84),214)+person(108,150,1.05,"d",H1,"curly",O,True,look=3)+person(372,150,1.05,"c",H2,"short",G,look=-3,front=r(-32,96,64,144,F,6)+l("M-26 98-20 52M26 98 20 52",F,7)+cross(0,130,24))+person(240,136,1.18,"b",H1,"scarf",T,True)+r(0,340,480,20,F)
I["phone"]=bg(S2,None)+shelf(92,"jBXobj",20,440)+person(230,148,1.2,"c",H1,"long",T,True,look=4,front=l("M-34 4C-38 -46 38 -46 34 4",N,5)+r(-41,-8,13,24,N,6)+l("M-34 14Q-28 30 -10 26",N,4)+c(-9,26,4,N))+table(300)+g(356,300,r(-54,-76,108,70,N,6)+r(-47,-69,94,56,C,2)+r(-36,-58,46,7,T,3)+r(-36,-44,66,6,W,3)+r(-36,-32,54,6,W,3)+r(-34,-8,68,8,SA,3))+bubble(336,30,104,60,W,c(364,60,6,O)+c(388,60,6,T)+c(412,60,6,G))+bottle(76,300,.95)
I["refill"]=bg(C,None)+c(330,120,80,PE)+table(296)+shadow(128,302,70)+bottle(104,298,1.35)+bottle(186,298,1,T)+g(334,196,r(-66,-132,132,262,N,18)+r(-57,-118,114,232,W,8)+r(-57,-118,114,36,F,8)+cross(0,-100,20)+bottle(0,0,.95)+r(-38,18,76,8,S2,4)+r(-28,34,56,8,S2,4)+r(-42,60,84,30,O,6)+l("M-9 75l7 7 13 -14",W,5),1,7)+capsule(236,290,1.2,O,W,-8)
shopi=lambda x,y,f,s=1:g(x,y,r(-54,-76,108,76,CR)+r(-60,-90,120,18,f,3)+"".join(p(f"M{-60+i*24} -72h24v9a12 9 0 0 1-24 0Z",f if i%2==0 else W) for i in range(5))+r(-42,-44,34,30,C)+r(8,-46,28,46,f)+cross(-25,-29,18,f),s)
I["transfer"]=bg("#d3e2e4",(240,82,52),206)+r(0,290,480,70,DK)+shopi(96,294,SA,1.15)+shopi(382,294,F,1.35)+l("M130 158C190 96 270 92 330 136",O,9,'stroke-dasharray="2 18"')+p("M318 116 354 150 306 152Z",O)+bottle(240,290,.95)+bottle(200,296,.7,T)+bottle(280,296,.7,G)
I["booking"]=bg(S2,(396,90,48))+table(300)+g(196,186,r(-120,-112,240,232,W,12)+r(-120,-112,240,52,F,12)+r(-120,-80,240,20,F)+l("M-66 -126V-98M66 -126V-98",N,10)+"".join((c(-90+a*36,-32+b*38,17,O)+l(f"M{-98+a*36} {-32+b*38}l6 7 11 -13",W,4.5) if (a,b)==(3,2) else r(-102+a*36,-44+b*38,24,24,MI if (a+b)%5 else C,5)) for a in range(6) for b in range(4)))+clock(388,226,52)
I["naloxone"]=bg(PE,None)+table(292)+shadow(230,298,130)+g(222,296,l("M-34 -166V-190H34V-166",N,10)+r(-122,-166,244,166,F,18)+r(-122,-92,244,8,G)+c(0,-88,46,W)+cross(0,-88,56,O))+g(402,300,r(-13,-96,26,34,W,8)+r(-26,-66,52,16,W,5)+r(-18,-50,36,50,T,6)+l("M-7 -106q7 -12 14 0",W,4))+heart(404,84,1.5,W)
I["reading"]=bg(C,(240,104,70))+table(292)+g(240,276,p("M0 0C-40 -26 -100 -28 -150 -14V-146C-100 -160 -40 -158 0 -130Z",W)+p("M0 0C40 -26 100 -28 150 -14V-146C100 -160 40 -158 0 -130Z",CR)+l("M0 -130V0",SA,4)+l("M-124 -118Q-70 -128 -26 -108M-124 -94Q-70 -104 -26 -84M-124 -70Q-70 -80 -26 -60M-124 -46Q-80 -54 -56 -46",S2,6)+heart(76,-84,1.5,O)+l("M34 -34Q80 -46 124 -38",S2,6))+plant(52,294,.95)+g(424,296,r(-24,-44,48,44,O,8)+l("M24 -34q18 2 14 18-4 10-14 8",O,7)+l("M-8 -56q-6 -10 0 -18M8 -56q-6 -10 0 -18",W,4))
def svg(b): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 360">{b}</svg>'
def _n(m): v=round(float(m[0]),1); return str(int(v)) if v==int(v) else str(v)
ILLUS={k:svg(re.sub(r"(?<![#\w])-?\d+\.\d{2,}",_n,v)) for k,v in I.items()}
