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

// Hero film: skipped for people who turn off motion or save data (they keep the still photo). Can always be paused.
const film=$('.film');if(film&&!matchMedia('(prefers-reduced-motion:reduce)').matches&&!navigator.connection?.saveData){const v=$('video',film),b=$('.play',film);v.src=matchMedia('(max-width:1280px)').matches?v.dataset.small:v.dataset.src;v.muted=true;
v.addEventListener('playing',()=>{film.classList.add('on');b.hidden=false;b.textContent='Pause video'});v.addEventListener('pause',()=>{b.textContent='Play video'});b.onclick=()=>v.paused?v.play():v.pause();v.play().catch(()=>{b.hidden=false;b.textContent='Play video'})}
