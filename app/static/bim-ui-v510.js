(()=>{
  const DBN='bim-tasks-offline-v1',STORE='actions';
  function dbOpen(){return new Promise((res,rej)=>{const r=indexedDB.open(DBN,1);r.onupgradeneeded=()=>{if(!r.result.objectStoreNames.contains(STORE))r.result.createObjectStore(STORE,{keyPath:'id'})};r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error)})}
  async function qAll(){const d=await dbOpen();return new Promise((res,rej)=>{const r=d.transaction(STORE,'readonly').objectStore(STORE).getAll();r.onsuccess=()=>res(r.result||[]);r.onerror=()=>rej(r.error)})}
  async function qPut(x){const d=await dbOpen();return new Promise((res,rej)=>{const r=d.transaction(STORE,'readwrite').objectStore(STORE).put(x);r.onsuccess=()=>res();r.onerror=()=>rej(r.error)})}
  async function qDel(id){const d=await dbOpen();return new Promise((res,rej)=>{const r=d.transaction(STORE,'readwrite').objectStore(STORE).delete(id);r.onsuccess=()=>res();r.onerror=()=>rej(r.error)})}
  function uid(){return crypto.randomUUID?crypto.randomUUID():Date.now()+'-'+Math.random().toString(16).slice(2)}

  window.bimRequest=async(url,opt={},cfg={})=>{try{const r=await fetch(url,opt);let x={};try{x=await r.clone().json()}catch{}if(r.status===401){location.href='/login';throw new Error('انتهت الجلسة')}if(!r.ok)throw Object.assign(new Error(x.detail||'تعذر تنفيذ العملية'),{http:true,status:r.status,payload:x});return x}catch(e){if(cfg.queueable&&!e.http){const id=uid();await qPut({id,url,method:opt.method||'POST',headers:opt.headers||{},body:opt.body||null,label:cfg.label||'عملية معلقة',status:'pending',createdAt:new Date().toISOString()});bimToast('تم حفظ العملية محليًا وستُرسل عند عودة السيرفر','warn');window.dispatchEvent(new Event('bim:queue-change'));return{offline_queued:true}}throw e}};
  async function flushQueue(){const actions=await qAll();for(const a of actions){if(a.status==='conflict')continue;try{const r=await fetch(a.url,{method:a.method,headers:a.headers||{},body:a.body});if(r.ok){await qDel(a.id)}else if([400,403,404,409].includes(r.status)){a.status='conflict';await qPut(a)}else break}catch{break}}updateConnection()}


  window.addEventListener('online',()=>{flushQueue().catch(()=>{});});

  window.bimEsc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  window.bimArDigits=v=>String(v??'').replace(/\d/g,d=>'٠١٢٣٤٥٦٧٨٩'[Number(d)]);
  window.bimDate=v=>{if(!v)return 'بدون موعد';let d=new Date(String(v).replace(' ','T'));if(Number.isNaN(d.getTime()))return bimArDigits(v);return new Intl.DateTimeFormat('ar-SY',{weekday:'long',day:'numeric',month:'long',year:'numeric',hour:'numeric',minute:'2-digit',hour12:true}).format(d).replace(/AM|a\.m\./ig,'صباحاً').replace(/PM|p\.m\./ig,'مساءً')};
  window.bimToast=(message,type='ok')=>{let st=document.querySelector('.bim-toast-stack');if(!st){st=document.createElement('div');st.className='bim-toast-stack';st.setAttribute('role','status');st.setAttribute('aria-live','polite');document.body.appendChild(st)}const t=document.createElement('div');t.className='bim-toast is-'+(type==='err'?'err':type==='warn'?'warn':'ok');t.textContent=message;st.appendChild(t);setTimeout(()=>t.remove(),3800)};

  // The old JS-built side menu, top bar and 12 s health ping lived here; every page is server-rendered (base.html) since 2026-10-31.
})();