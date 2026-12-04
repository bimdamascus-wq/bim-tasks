/* Page shell of the 2026-10-31 design (base.html): menu on phones, search, date, server connection state. */
(()=>{'use strict';
const $=id=>document.getElementById(id);
function init(){
  const side=$('dsSide'),menu=$('dsMenu'),shade=$('dsShade');
  if(menu&&side){
    const set=open=>{document.body.classList.toggle('ds-nav-open',open);menu.setAttribute('aria-expanded',String(open));menu.setAttribute('aria-label',open?'إغلاق القائمة':'فتح القائمة');if(shade)shade.hidden=!open};
    const wide=matchMedia('(min-width:1101px)');  // wide screens: the button shrinks the side menu to icons (remembered); narrow: drawer
    const mini=on=>{document.body.classList.toggle('ds-nav-mini',on);menu.setAttribute('aria-expanded',String(!on));menu.setAttribute('aria-label',on?'توسيع القائمة':'تصغير القائمة');try{localStorage.setItem('bimNavMini',on?'1':'0')}catch(e){}};
    if(wide.matches)mini(document.body.classList.contains('ds-nav-mini'));else menu.setAttribute('aria-expanded','false');
    menu.addEventListener('click',()=>wide.matches?mini(!document.body.classList.contains('ds-nav-mini')):set(!document.body.classList.contains('ds-nav-open')));
    shade&&shade.addEventListener('click',()=>set(false));
    document.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.body.classList.contains('ds-nav-open')){set(false);menu.focus()}});
    const act=side.querySelector('.is-active');if(act&&act.scrollIntoView)act.scrollIntoView({block:'nearest'});
  }
  const q=$('dsSearch');
  if(q)q.addEventListener('keydown',e=>{if(e.key==='Enter'&&q.value.trim())location.href='/tasks?view=table&q='+encodeURIComponent(q.value.trim())});
  const t=$('dsToday');
  if(t)t.textContent=new Intl.DateTimeFormat('ar-SY',{weekday:'long',day:'numeric',month:'long'}).format(new Date());
  const st=$('dsState');
  async function health(){
    if(!st)return;
    try{const c=new AbortController(),h=setTimeout(()=>c.abort(),7000);
      const r=await fetch('/api/me',{cache:'no-store',signal:c.signal});  // any role; /api/client-status is admin-only (403 noise for employees)
      clearTimeout(h);
      if(r.status===401){location.href='/login';return}
      if(r.ok){st.className='ds-state is-on';st.lastElementChild.textContent='متصل';return}
    }catch(e){}
    st.className='ds-state is-off';st.lastElementChild.textContent='غير متصل';
  }
  health();setInterval(()=>{if(!document.hidden)health()},15000);  // no pings from background tabs
  bell();
}
/* /tasks#table, #quick, #board, #cards open that view of "المهام" (old links and bookmarks). */
if(location.pathname==='/tasks'&&/^#(cards|table|quick|board)$/.test(location.hash)&&!new URLSearchParams(location.search).get('view')){
  location.replace('/tasks?view='+location.hash.slice(1));
}
/* Employee name -> employee profile (pages build their rows in JS). */
window.bimEmpLink=(id,name)=>id?`<a class="emp-link" href="/employee/${encodeURIComponent(id)}">${window.bimEsc?bimEsc(name):name}</a>`:(window.bimEsc?bimEsc(name||''):(name||''));
/* settings pages: <nav class="cnav" data-auto> lists every .cfg-sec[id] and marks the one in view */
document.addEventListener('DOMContentLoaded',()=>{const n=document.querySelector('nav.cnav[data-auto]');if(!n)return;const secs=[...document.querySelectorAll('.cfg-sec[id]')];
 n.insertAdjacentHTML('beforeend',secs.map(x=>`<a href="#${x.id}">${bimEsc((x.querySelector('header h2')||{}).textContent||x.id)}</a>`).join(''));
 if('IntersectionObserver' in window){const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)n.querySelectorAll('a').forEach(a=>a.classList.toggle('on',a.getAttribute('href')==='#'+e.target.id))}),{rootMargin:'-130px 0px -60% 0px'});secs.forEach(x=>io.observe(x))}});
/* structural layout helpers (2026-12-04): head facts and rail lists. items: [{v,label,n,cls}] */
window.bimFacts=(el,items)=>{if(el)el.innerHTML=items.map(x=>`<div class="${x.cls||''}"><b>${bimArDigits(x.n)}</b><span>${bimEsc(x.label)}</span></div>`).join('')};
window.bimRail=(el,items,cur,pick)=>{if(!el)return;el.innerHTML=items.map(x=>`<button type="button" class="${String(x.v)===String(cur)?'on':''}" data-v="${bimEsc(String(x.v))}">${bimEsc(x.label)}${x.n==null?'':`<i class="${x.cls||''}">${bimArDigits(x.n)}</i>`}</button>`).join('');if(!el.dataset.bound){el.dataset.bound='1';el.addEventListener('click',e=>{const b=e.target.closest('button[data-v]');if(b)el._pick(b.dataset.v)})}el._pick=pick};
window.bimCount=(rows,key)=>{const m=new Map();rows.forEach(r=>{const k=typeof key==='function'?key(r):r[key];m.set(k,(m.get(k)||0)+1)});return m};
/* Notification bell (managers and supervisors): unread count, list, mark as read, click opens the task. */
function bell(){
  const box=$('dsBell');if(!box)return;
  const btn=$('dsBellBtn'),panel=$('dsBellPanel'),list=$('dsBellList'),count=$('dsBellCount'),all=$('dsBellAll');
  const ICON={late:'⏰',comment:'💬',attachment:'📎',done:'✅',new:'🆕'};
  const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const ar=v=>String(v??'').replace(/\d/g,d=>'٠١٢٣٤٥٦٧٨٩'[+d]);
  const when=v=>{const d=new Date(String(v).replace(' ','T')+'Z');if(isNaN(d))return '';const m=Math.round((Date.now()-d)/60000);
    if(m<1)return 'الآن';if(m<60)return 'منذ '+ar(m)+' د';if(m<1440)return 'منذ '+ar(Math.round(m/60))+' س';
    return new Intl.DateTimeFormat('ar-SY',{day:'numeric',month:'long',hour:'numeric',minute:'2-digit'}).format(d)};
  let items=[];
  async function load(){try{const r=await fetch('/api/inbox',{cache:'no-store'});if(!r.ok)return;const d=await r.json();items=d.items||[];
    count.hidden=!d.unread;count.textContent=d.unread>99?'٩٩+':ar(d.unread);btn.setAttribute('aria-label','التنبيهات'+(d.unread?': '+ar(d.unread)+' غير مقروءة':''));draw()}catch(e){}}
  function draw(){list.innerHTML=items.length?items.map(i=>`<a class="ds-bell-item${i.read_at?'':' is-unread'}" href="${i.task_id?'/task/'+i.task_id:'#'}" data-id="${i.id}"><span class="ic" aria-hidden="true">${ICON[i.kind]||'🔔'}</span><span class="tx">${esc(i.text)}<small>${when(i.created_at)}</small></span></a>`).join(''):'<p class="ds-bell-empty">لا توجد تنبيهات</p>'}
  const post=u=>fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'}).catch(()=>{});
  const open=v=>{panel.hidden=!v;btn.setAttribute('aria-expanded',String(v));if(v)load()};
  btn.addEventListener('click',e=>{e.stopPropagation();open(panel.hidden)});
  document.addEventListener('click',e=>{if(!panel.hidden&&!box.contains(e.target))open(false)});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!panel.hidden){open(false);btn.focus()}});
  list.addEventListener('click',async e=>{const a=e.target.closest('.ds-bell-item');if(!a)return;e.preventDefault();await post('/api/inbox/'+a.dataset.id+'/read');if(a.getAttribute('href')!=='#')location.href=a.getAttribute('href');else load()});
  all.addEventListener('click',async()=>{await post('/api/inbox/read-all');load()});
  load();setInterval(()=>{if(!document.hidden)load()},60000);
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();

/* Colour words: status/priority cells become pills, selects carry their value for colouring. Display only. */
const WORDS=new Set(['جديدة','بدأت','قيد التنفيذ','بانتظار','تم','ملغاة','عاجلة','عالية','عادي','منخفضة','نشط','معطل','مربوط','غير مربوط']);
function tagCells(root){
  for(const el of root.querySelectorAll('td,span.status-pill,span.prio-pill')){
    if(el.dataset.dsTag||el.children.length)continue;
    const t=(el.textContent||'').trim();
    if(!WORDS.has(t))continue;
    el.dataset.dsTag='1';
    if(el.tagName==='TD'){const s=document.createElement('span');s.className='ds-tag';s.dataset.v=t;s.textContent=t;el.textContent='';el.append(s)}
    else{el.classList.add('ds-tag');el.dataset.v=t}
  }
  for(const sel of root.querySelectorAll('select')){
    if(!sel.dataset.dsWatch){sel.dataset.dsWatch='1';sel.addEventListener('change',()=>{sel.dataset.v=sel.value})}
    if(WORDS.has(sel.value))sel.dataset.v=sel.value;else delete sel.dataset.v;
  }
}
/* Native date inputs show the browser's (often English) format: show the same value in Arabic on top of it. */
const fmtDT=new Intl.DateTimeFormat('ar-SY',{day:'numeric',month:'long',year:'numeric',hour:'numeric',minute:'2-digit'});
const fmtD=new Intl.DateTimeFormat('ar-SY',{day:'numeric',month:'long',year:'numeric'});
function dateText(inp){const v=inp.value;if(!v)return '';const d=new Date(inp.type==='date'?v+'T00:00':v);if(isNaN(d))return '';return (inp.type==='date'?fmtD:fmtDT).format(d).replace(/AM/i,'ص').replace(/PM/i,'م')}
function arDates(root){
  for(const inp of root.querySelectorAll('input[type=datetime-local],input[type=date]')){
    if(!inp.dataset.dsDate){
      inp.dataset.dsDate='1';
      const w=document.createElement('span');w.className='ds-date';inp.parentNode.insertBefore(w,inp);w.append(inp);
      const t=document.createElement('span');t.className='ds-date-text';t.setAttribute('aria-hidden','true');w.append(t);
      for(const ev of ['input','change','blur'])inp.addEventListener(ev,()=>refreshDate(inp));
    }
    refreshDate(inp);
  }
}
function refreshDate(inp){const w=inp.parentNode;if(!w||!w.classList||!w.classList.contains('ds-date'))return;const t=dateText(inp);const el=w.lastElementChild;el.textContent=t||(inp.type==='date'?'بدون تاريخ':'بدون موعد');el.classList.toggle('is-empty',!t);w.classList.add('has-text')}
/* Standing rule (owner 2026-11-02): every table column is as wide as its longest cell, no wider. Short columns never
   wrap; only a long-text column (task title, notes, message...) may wrap, up to a sensible width (bim-ds.css). */
const LONG=/المهمة|المهام|العنوان|ملاحظ|الرسالة|النص|الوصف|التفاصيل|السبب|التعليق|الخطأ|الإجراء الذي|البيان|المحتوى|التعليمات/;
function fitTables(root){
  for(const t of root.querySelectorAll('table')){
    if(t.closest('.ds-side,.bim-excel-menu'))continue;
    const p=t.parentElement;
    if(p&&!t.closest('.scroll-box,.ds-tscroll,.table-wrap')&&getComputedStyle(p).overflowX==='visible'){const w=document.createElement('div');w.className='ds-tscroll';p.insertBefore(w,t);w.append(t)}
    const heads=[...(t.tHead?.rows[0]?.cells||[])];const body=t.tBodies[0];if(!body)continue;
    const n=Math.max(heads.length,...[...body.rows].slice(0,60).map(r=>r.cells.length),0);let anyLong=false;
    for(let i=0;i<n;i++){
      const h=heads[i];let max=0;for(const r of [...body.rows].slice(0,80)){const c=r.cells[i];if(c&&c.colSpan===1&&!c.querySelector('input,select,textarea,button')){max=Math.max(max,(c.textContent||'').trim().length)}}
      const long=max>48||(h&&LONG.test(h.textContent||'')&&max>14);  // a header like «المهام المفتوحة» over short numbers is not a text column
      if(long)anyLong=true;
      if(h)h.classList.toggle('ds-col-wrap',!!long);
      for(const r of body.rows){const c=r.cells[i];if(c&&c.colSpan===1)c.classList.toggle('ds-col-wrap',!!long)}
    }
    if(!t.hasAttribute('data-plain'))t.classList.toggle('ds-fill',anyLong);
  }
}
let pending=null;
function enhance(){pending=null;try{tagCells(document);arDates(document);fitTables(document)}catch(e){}}
function schedule(){if(!pending)pending=setTimeout(enhance,150)}
function startEnhance(){enhance();new MutationObserver(schedule).observe(document.body,{childList:true,subtree:true});setInterval(()=>{for(const i of document.querySelectorAll('input[data-ds-date]'))refreshDate(i)},2000)}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',startEnhance);else startEnhance();
})();
/* Delete an employee (employees page + employee profile). Reversible "delete" of app/lifecycle.py: the record is hidden,
   logins stop, history stays. Open tasks do NOT move by themselves, so the dialog offers to hand them over first
   (POST /api/handover, needs users.manage) before DELETE /api/employees/{id} (needs employees.edit). */
window.bimDeleteEmployee=async(id,name,canMove)=>{
  const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const ar=v=>String(v??'').replace(/\d/g,d=>'٠١٢٣٤٥٦٧٨٩'[+d]);
  const json={'Content-Type':'application/json'};
  let open=[],people=[];
  try{
    if(canMove){open=(await bimRequest('/api/handover/preview',{method:'POST',headers:json,body:JSON.stringify({from_employee:id})})).tasks||[];
      people=(await bimRequest('/api/task-options/employees')).filter(e=>+e.id!==+id)}
    else open=(await bimRequest('/api/tasks?employee_id='+id)).filter(t=>!['تم','ملغاة'].includes(t.status));
  }catch(e){bimToast(e.message,'err');return false}
  const d=document.createElement('dialog');d.className='ds-dialog';d.dir='rtl';
  d.innerHTML=`<form method="dialog"><h2>حذف الموظف: ${esc(name)}</h2>
   <p>بينخفى من القوائم وما بيقدر يفوت عالنظام، ومهامه القديمة وسجله بيضلّوا محفوظين. فيك ترجّعه من «إدارة السجلات والحذف».</p>
   ${open.length?`<p class="ds-dialog-warn">عنده <b>${ar(open.length)}</b> ${open.length===1?'مهمة مفتوحة':'مهام مفتوحة'}، وما بتنتقل لحالها.</p>
     ${canMove?`<label for="dsMoveTo">انقل مهامه المفتوحة إلى</label><select id="dsMoveTo"><option value="">— خلّيها باسمه —</option>${people.map(e=>`<option value="${e.id}">${esc(e.name)}</option>`).join('')}</select>`
       :'<p>لنقل المهام قبل الحذف: صفحة «تسليم الأعمال».</p>'}`:'<p>ما عنده مهام مفتوحة.</p>'}
   <div class="ds-dialog-actions"><button value="cancel" class="btn-light">إلغاء</button><button value="ok" class="btn-danger" id="dsDelOk">حذف الموظف</button></div></form>`;
  document.body.append(d);
  const answer=await new Promise(res=>{d.addEventListener('close',()=>res(d.returnValue),{once:true});d.showModal()});
  const to=d.querySelector('#dsMoveTo')?.value||'';d.remove();
  if(answer!=='ok')return false;
  try{
    if(to&&open.length){await bimRequest('/api/handover',{method:'POST',headers:json,body:JSON.stringify({from_employee:id,to_employee:+to,task_ids:open.map(t=>t.id)})});bimToast('انتقلت المهام المفتوحة')}
    await bimRequest('/api/employees/'+id,{method:'DELETE'});bimToast('انحذف الموظف '+name);return true;
  }catch(e){bimToast(e.message,'err');return false}
};

/* Searchable long lists (owner 2026-11-29): a click on any <select> with 10+ choices (employees ...) opens a box with
   a search field above the choices. The <select> itself stays, so every page's code and the keyboard keep working;
   picking sets its value and fires 'change' like a normal choice. Phones keep their own picker. */
(()=>{'use strict';
if(!matchMedia('(pointer:fine)').matches)return;
let pop=null,cur=null;
const close=()=>{if(pop){pop.remove();pop=null;if(cur)cur.focus();cur=null}};
function open(sel){
  close();cur=sel;pop=document.createElement('div');pop.className='ds-pick';pop.setAttribute('role','dialog');
  pop.innerHTML='<input type="search" placeholder="ابحث…" aria-label="بحث في القائمة"><div class="ds-pick-list" role="listbox"></div>';
  document.body.append(pop);
  const r=sel.getBoundingClientRect(),inp=pop.firstChild,list=pop.lastChild;
  pop.style.minWidth=Math.max(r.width,220)+'px';pop.style.top=Math.min(r.bottom+4,innerHeight-320)+'px';
  pop.style.right=Math.max(8,innerWidth-r.right)+'px';
  const draw=()=>{const q=inp.value.trim();list.innerHTML='';
    [...sel.options].forEach(o=>{if(o.hidden||o.disabled||(q&&!o.text.includes(q)))return;
      const b=document.createElement('button');b.type='button';b.role='option';b.textContent=o.text;if(o.selected)b.className='on';
      b.onclick=()=>{sel.value=o.value;sel.dispatchEvent(new Event('input',{bubbles:true}));sel.dispatchEvent(new Event('change',{bubbles:true}));close()};
      list.append(b)});
    if(!list.children.length)list.innerHTML='<p>ما في نتيجة</p>'};
  inp.oninput=draw;draw();inp.focus();
  inp.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();const b=list.querySelector('button');if(b)b.click()}};
}
document.addEventListener('mousedown',e=>{
  if(pop&&pop.contains(e.target))return;
  const sel=e.target.closest&&e.target.closest('select');
  if(sel&&!sel.multiple&&!sel.disabled&&sel.options.length>=8&&e.button===0){e.preventDefault();open(sel);return}
  close();
},true);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&pop)close()});
addEventListener('scroll',e=>{if(pop&&!pop.contains(e.target))close()},true);
})();

/* Full text on hover (owner 2026-11-29, «متل Excel»): any cell, link or field whose text is cut shows all of it in a
   tooltip when the mouse rests on it. */
document.addEventListener('mouseover',e=>{
  const el=e.target.closest&&e.target.closest('td,th,a,span,b,input:not([type=checkbox]):not([type=radio]),.employee-task-title');
  if(!el||(el.title&&!el.dataset.dsTip))return;
  const text=el.tagName==='INPUT'?el.value:el.textContent.trim();
  const cut=el.scrollWidth>el.clientWidth+1||el.scrollHeight>el.clientHeight+1;
  if(cut&&text){el.title=text;el.dataset.dsTip='1'}else if(el.dataset.dsTip){el.removeAttribute('title');delete el.dataset.dsTip}
},{passive:true});
