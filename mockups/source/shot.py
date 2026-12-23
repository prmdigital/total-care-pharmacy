import sys
from playwright.sync_api import sync_playwright
a=sys.argv[1:]
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome")
    for j in a:
        f,o,w,s=j.split(",")
        pg=b.new_page(viewport={"width":int(w),"height":900},device_scale_factor=float(s))
        pg.on("console",lambda m:print("console",m.text)); pg.on("pageerror",lambda e:print("ERR",e))
        pg.goto("file:///C:/Total%20Care%20Pharmacy/mockups/source/"+f,wait_until="networkidle")
        pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
        print(o,pg.evaluate("[document.documentElement.scrollWidth,document.documentElement.scrollHeight, [...document.fonts].filter(f=>f.status=='loaded').map(f=>f.family).filter((v,i,a)=>a.indexOf(v)==i).join()]"))
        pg.screenshot(path=o,full_page=True); pg.close()
    b.close()
