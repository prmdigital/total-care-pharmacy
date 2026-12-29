const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const nav=$('.nav'),burger=$('.burger'),drop=$('.drop'),dbtn=$('.drop>button');
const setMenu=o=>{nav.classList.toggle('show',o);burger.setAttribute('aria-expanded',o)},setDrop=o=>{drop.classList.toggle('open',o);dbtn.setAttribute('aria-expanded',o)};
burger.onclick=()=>setMenu(!nav.classList.contains('show'));dbtn.onclick=()=>setDrop(!drop.classList.contains('open'));
document.addEventListener('click',e=>{if(!drop.contains(e.target))setDrop(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){if(drop.classList.contains('open')){setDrop(false);dbtn.focus()}else if(nav.classList.contains('show')){setMenu(false);burger.focus()}}});
const help=$('.help');$$('.helpb').forEach(b=>b.onclick=()=>help.showModal());$('.help header button').onclick=()=>help.close();help.onclick=e=>{if(e.target===help)help.close()};
$$('form.form').forEach(f=>{const topic=new URLSearchParams(location.search).get('for'),sel=f.elements.topic;if(topic&&sel&&[...sel.options].some(o=>o.value===topic))sel.value=topic;
f.addEventListener('submit',async e=>{e.preventDefault();const m=$('.result',f),say=(t,bad)=>{m.className='full msg result'+(bad?' err':'');m.textContent=t;m.focus()};const url=f.dataset.endpoint,tel=f.dataset.phone;
if(f.elements.website.value)return;const b=$('button[type=submit]',f);b.disabled=true;
try{const r=await fetch(url,{method:'POST',headers:{Accept:'application/json'},body:new FormData(f)});if(!r.ok)throw 0;f.reset();say('We have your request. We will call you to confirm.')}catch{say(`Your request did not go through. Please try again, or call us at ${tel}.`,true)}b.disabled=false})});

// Motion: the hero film, the drawings and the river lines. Skipped for people who turn off motion or save data (they keep the still pictures).
// "Pause animations" in the footer stops everything and is remembered.
if(!matchMedia('(prefers-reduced-motion:reduce)').matches&&!navigator.connection?.saveData){
const root=document.documentElement,film=$('.film'),v=film&&$('video',film),btn=$('.motion'),mem=x=>{try{return x===undefined?localStorage.calm:x?localStorage.calm=1:localStorage.removeItem('calm')}catch{}};
const calm=o=>{root.classList.toggle('calm',o);btn.textContent=o?'Play animations':'Pause animations';if(v)o?v.pause():(v.src||(v.src=matchMedia('(max-width:780px)').matches?v.dataset.small:v.dataset.src),v.muted=true,v.play().catch(()=>{}))};
if(v)v.addEventListener('playing',()=>film.classList.add('on'));
const live=$$('.live'),rivers=$$('.hero,.phead,.band');if(v||live.length||rivers.length){btn.hidden=false;calm(!!mem());btn.onclick=()=>{const o=!root.classList.contains('calm');mem(o);calm(o)}}
// a drawing gets its moving parts when it comes near the screen, once all of them have loaded, and rests when off screen
const parts=async a=>{const t=$('template',a);if(!t)return;const c=document.importNode(t.content,true),still=$('img',a),q=[...c.querySelectorAll('img')];t.remove();
try{await Promise.all(q.map(i=>i.decode()));$('.cv',a).append(c);still.remove()}catch{}};
const see=new IntersectionObserver(es=>es.forEach(e=>{e.target.classList.toggle('go',e.isIntersecting);if(e.isIntersecting)parts(e.target)}),{rootMargin:'120px'});live.forEach(a=>see.observe(a));
// River and wood-grain lines: the formulas of src/patterns/draw.py with a slow current (one swell takes about half a minute).
// At time 0 they match the still picture. The stones float along, so no line ever crosses one.
const SLOW=.2,RIVER={gap:25,from:0,stones:[[1130,250,96],[1370,430,56],[880,470,40],[330,170,48]],wave:(x,t)=>60*Math.sin(x/1600*6.9+.4-t*SLOW)+18*Math.sin(x/190-t*SLOW*1.4)},
GRAIN={gap:26,from:-150,up:true,stones:[[420,300,46],[860,640,30]],wave:(x,t)=>26*Math.sin(x/1200*6.3-t*SLOW)+9*Math.sin(x/140-t*SLOW*1.4)};
rivers.forEach(sec=>{const band=sec.matches('.band'),up=band&&!sec.matches('.people'),{gap,from,wave,stones}=up?GRAIN:RIVER,cv=document.createElement('canvas'),c=cv.getContext('2d');
let t=0,last=0,id=0,s=1,ox=0,oy=0,X=[],lines=[],st=[];cv.className='flow';cv.setAttribute('aria-hidden','true');let ink='#fff';
const go=(m,x,y,x2,y2)=>up?(m?c.moveTo(y,x):c.quadraticCurveTo(y,x,y2,x2)):(m?c.moveTo(x,y):c.quadraticCurveTo(x,y,x2,y2));  // grain runs top to bottom
const draw=()=>{const k=cv.width/sec.clientWidth,n=X.length-1;c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,cv.width,cv.height);c.setTransform(s*k,0,0,s*k,ox*k,oy*k);c.lineWidth=1.6;c.strokeStyle=ink;c.beginPath();
const w=X.map(x=>wave(x,t));
for(const y of lines){go(1,X[0],y[0]+w[0]);for(let i=1;i<n;i++)go(0,X[i],y[i]+w[i],(X[i]+X[i+1])/2,(y[i]+w[i]+y[i+1]+w[i+1])/2)}
for(const[cx,cy,r]of st){const y=cy+wave(cx,t)-wave(cx,0);up?(c.moveTo(y+r*.8,cx),c.arc(y,cx,r*.8,0,7)):(c.moveTo(cx+r*.8,y),c.arc(cx,y,r*.8,0,7))}c.stroke()};
const size=()=>{const w=sec.clientWidth,h=sec.clientHeight,k=Math.min(devicePixelRatio||1,2);if(!w||!h)return;cv.width=Math.round(w*k);cv.height=Math.round(h*k);
if(up){s=1;ox=(w-900)/2;oy=(h-1200)*.3}else{s=Math.max(w/1600,h/640);ox=(w-1600*s)/2;oy=(h-640*s)/2}
const x0=-ox/s,x1=(w-ox)/s,y0=-oy/s,y1=(h-oy)/s,[a0,a1,b0,b1]=up?[y0,y1,x0,x1]:[x0,x1,y0,y1];  // visible part: a along the lines, b across them
X=[];for(let x=Math.floor(a0/25)*25-50;x<=a1+75;x+=25)X.push(x);
st=stones;if(up){st=[];for(let q=Math.floor(b0/900);q<=Math.floor(b1/900);q++)for(const[cx,cy,r]of stones)st.push([cx,cy+q*900,r])}
lines=[];for(let l=from+Math.floor((b0-240-from)/gap)*gap;l<=b1+240;l+=gap)lines.push(X.map(x=>l+st.reduce((y,[cx,cy,r])=>{const d=l+wave(cx,0)-cy;return y+(d<0?-1:1)*(Math.hypot(d,1.25*r)-Math.abs(d))*Math.exp(-(((x-cx)/(1.7*r))**2))},0)));draw()};
const step=n=>{id=requestAnimationFrame(step);if(n-last<30)return;if(!root.classList.contains('calm')){t+=Math.min(n-last,60)/1000;draw()}last=n};
sec.prepend(cv);ink=getComputedStyle(cv).color;sec.classList.add('wavy');new ResizeObserver(size).observe(sec);
new IntersectionObserver(([e])=>{cancelAnimationFrame(id);if(e.isIntersecting){last=performance.now();id=requestAnimationFrame(step)}}).observe(sec)})}
