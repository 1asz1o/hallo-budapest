/* Halló, Budapest! – szerzői szövegszerkesztő (csak a tulajdonosnak). A javított szövegek a „panelszoveg” gyűjteménybe kerülnek. */
(function(){
const L=document.documentElement.lang||'hu';
const S={hu:['✎ Szövegek szerkesztése','Mentés','Mégse','Szerkesztés: kattints a jobb oldali szövegbe, és írd át. Mentéskor mindenkinek így jelenik meg.','Mentve','Nincs változás','Mentés sikertelen: ','Visszaállítás (e nézet eredeti szövegei)','Biztosan visszaállítod e nézet eredeti szövegeit?'],
 en:['✎ Edit texts','Save','Cancel','Editing: click into the text on the right and change it. Saved changes are shown to everyone.','Saved','No changes','Save failed: ','Restore original texts of this view','Restore the original texts of this view?'],
 fr:['✎ Modifier les textes','Enregistrer','Annuler','Modification : cliquez dans le texte à droite et modifiez-le. Les changements enregistrés s’affichent pour tous.','Enregistré','Aucun changement','Échec : ','Rétablir les textes d’origine de cette vue','Rétablir les textes d’origine de cette vue ?'],
 de:['✎ Texte bearbeiten','Speichern','Abbrechen','Bearbeiten: in den Text rechts klicken und ändern. Gespeicherte Änderungen sehen alle.','Gespeichert','Keine Änderungen','Speichern fehlgeschlagen: ','Originaltexte dieser Ansicht wiederherstellen','Originaltexte dieser Ansicht wiederherstellen?']}[L]||null;
if(!S) return;
const SEL='h2,h3,h4,h5,p,li,figcaption,div.jvinfo,div.note';
let DB=null, OVR={}, APPLYING=false, EDIT=null, PUR=null;
const nezet=()=>(location.hash.slice(1).split(/[?&]/)[0]||'varos');
const kulcs=v=>L+'__'+v.replace(/[^A-Za-z0-9_-]/g,'_');
const tarolok=()=>['res','page'].map(i=>document.getElementById(i)).filter(e=>e&&e.style.display!=='none'&&e.offsetParent!==null);
const jelolt=c=>[...c.querySelectorAll(SEL)].filter(e=>!e.querySelector('input,select,button,textarea,canvas,svg,table')&&!e.closest('.ac,#edbar'));
function tiszta(h){ if(PUR) return PUR.sanitize(h,{FORBID_TAGS:['style','form','input','button','select','textarea','script','iframe'],FORBID_ATTR:['style']});
  const d=new DOMParser().parseFromString(h,'text/html'); return (d.body.textContent||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
function alkalmaz(){
  if(EDIT) return; const o=OVR[kulcs(nezet())]; if(!o||!o.v||!o.v.length) return;
  APPLYING=true;
  try{ tarolok().forEach(c=>{ const els=jelolt(c);
    o.v.forEach(x=>{ const el=els.find(e=>e.tagName===x.tag&&e.innerHTML===x.eredeti&&!e.dataset.edk); if(!el) return;
      if(!x.uj){ el.remove(); return; }
      let uj; if(PUR){ const t=document.createElement('template'); t.innerHTML=tiszta(x.uj); uj=[...t.content.childNodes]; }
      else { const n=document.createElement(x.tag); n.textContent=new DOMParser().parseFromString(x.uj,'text/html').body.textContent||''; uj=[n]; } uj.forEach(n=>{ if(n.nodeType===1) n.dataset.edk='1'; }); const f=uj.find(n=>n.nodeType===1); if(f) f.dataset.edorig=x.eredeti;
      el.replaceWith(...uj); }); }); }
  finally{ setTimeout(()=>{APPLYING=false;},0); }
}
function figyel(){ ['res','page'].forEach(i=>{ const c=document.getElementById(i); if(!c) return;
  new MutationObserver(()=>{ if(!APPLYING&&!EDIT) { clearTimeout(c._edt); c._edt=setTimeout(alkalmaz,30); } }).observe(c,{childList:true}); }); }
function bar(){
  let b=document.getElementById('edbar'); if(b) return b;
  b=document.createElement('div'); b.id='edbar';
  b.innerHTML=`<span></span><button class="ok"></button><button class="no"></button><button class="rv"></button>`;
  b.children[0].textContent=S[3]; b.children[1].textContent=S[1]; b.children[2].textContent=S[2]; b.children[3].textContent=S[7];
  document.body.appendChild(b); return b;
}
function indit(){
  if(EDIT) return; const cs=tarolok(); if(!cs.length) return;
  EDIT={v:nezet(),cs,snap:[]};
  cs.forEach(c=>jelolt(c).forEach(e=>EDIT.snap.push({e,tag:e.tagName,orig:e.dataset.edorig||e.innerHTML,most:e.innerHTML})));
  cs.forEach(c=>{ c.contentEditable='true'; c.classList.add('edit-on'); });
  const b=bar(); b.style.display='flex';
  b.querySelector('.ok').onclick=ment; b.querySelector('.no').onclick=()=>{ zar(); location.reload(); };
  b.querySelector('.rv').onclick=async()=>{ if(!confirm(S[8])) return; try{ await DB.doc('panelszoveg/'+kulcs(EDIT.v)).delete(); }catch(e){} zar(); location.reload(); };
}
function zar(){ if(!EDIT) return; EDIT.cs.forEach(c=>{ c.contentEditable='false'; c.classList.remove('edit-on'); }); const b=document.getElementById('edbar'); if(b) b.style.display='none'; EDIT=null; }
async function ment(){
  const k=kulcs(EDIT.v); const regi=(OVR[k]&&OVR[k].v)||[]; const snapEls=new Set(EDIT.snap.map(s=>s.e));
  const valt=[];
  EDIT.snap.forEach(s=>{
    if(!s.e.isConnected){ valt.push({tag:s.tag,eredeti:s.orig,uj:''}); return; }
    let html=s.e.outerHTML, n=s.e.nextSibling;
    while(n&&!(n.nodeType===1&&(snapEls.has(n)||n.querySelector&&[...snapEls].some(x=>n.contains(x))))){ if(n.nodeType===1) html+=n.outerHTML; else if(n.textContent.trim()) html+=n.textContent; n=n.nextSibling; }
    if(s.e.innerHTML!==s.most||html!==s.e.outerHTML) valt.push({tag:s.tag,eredeti:s.orig,uj:html.replace(/ data-edk="1"| data-edorig="[^"]*"/g,'')});
  });
  if(!valt.length){ zar(); return toast(S[5]); }
  const m=new Map(regi.map(x=>[x.tag+'|'+x.eredeti,x])); valt.forEach(x=>m.set(x.tag+'|'+x.eredeti,x));
  const doc={lang:L,nezet:EDIT.v,v:[...m.values()],ido:new Date().toISOString()};
  try{ await DB.doc('panelszoveg/'+k).set(doc); OVR[k]=doc; zar(); toast(S[4]); }
  catch(e){ toast(S[6]+(e&&e.message||e)); }
}
function toast(t){ const d=document.createElement('div'); d.className='edtoast'; d.textContent=t; document.body.appendChild(d); setTimeout(()=>d.remove(),2600); }
function stilus(){ const st=document.createElement('style'); st.textContent=`#edbtn{display:none;margin:6px 16px 0;font:600 11.5px Inter,sans-serif;padding:5px 10px;border-radius:12px;border:1px solid var(--accent);background:transparent;color:var(--accent);cursor:pointer}
body.ed-owner #edbtn{display:inline-block}
.edit-on{outline:2px dashed #c0703f;outline-offset:4px;cursor:text}.edit-on :is(${SEL}):hover{background:rgba(192,112,63,.08)}
#edbar{display:none;position:fixed;left:50%;bottom:14px;transform:translateX(-50%);z-index:9999;gap:8px;align-items:center;background:#222;color:#fff;padding:8px 12px;border-radius:14px;font:12px Inter,sans-serif;box-shadow:0 4px 18px rgba(0,0,0,.3);max-width:92vw}
#edbar button{font:600 11.5px Inter,sans-serif;padding:4px 10px;border-radius:10px;border:0;cursor:pointer}#edbar .ok{background:#c0703f;color:#fff}#edbar .rv{background:transparent;color:#ddd;text-decoration:underline}
.edtoast{position:fixed;left:50%;bottom:64px;transform:translateX(-50%);background:#222;color:#fff;padding:6px 12px;border-radius:10px;font:12px Inter,sans-serif;z-index:9999}`; document.head.appendChild(st); }
function gomb(){ const a=document.getElementById('jvadmin'); const b=document.createElement('button'); b.id='edbtn'; b.textContent=S[0]; b.title=S[3]; b.onclick=()=>EDIT?null:indit();
  if(a) a.after(b); else document.body.appendChild(b); }
function dompurify(){ return new Promise(res=>{ const s=document.createElement('script'); s.src='https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js'; s.onload=()=>{PUR=window.DOMPurify||null;res();}; s.onerror=()=>res(); document.head.appendChild(s); setTimeout(res,8000); }); }
stilus(); gomb(); figyel();
window.addEventListener('hashchange',()=>{ if(EDIT) zar(); });
if(window.claude&&window.claude.use){
  window.claude.use('db').then(async db=>{ if(!db) return; DB=db; await dompurify();
    try{ db.collection('panelszoveg').onSnapshot(sn=>{ OVR={}; (sn.docs||sn).forEach(d=>{ const v=d.data?d.data():d; if(v&&v.lang&&v.nezet) OVR[v.lang+'__'+v.nezet.replace(/[^A-Za-z0-9_-]/g,'_')]=v; }); alkalmaz(); }); }catch(e){}
    try{ const u=await window.claude.use('user'); if(u&&u.isOwner&&await u.isOwner()) document.body.classList.add('ed-owner'); }catch(e){}
  }).catch(()=>{});
}
})();
