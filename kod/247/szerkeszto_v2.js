/* Halló, Budapest! – szerzői szerkesztő, 2. változat (247; csak a tulajdonosnak).
   Formázósáv, HTML-nézet, szakaszonkénti mentés a „panelszoveg” gyűjteménybe (mező: s).
   A szakasz = egy alcím (h3/h4) és az utána következő elemek a következő alcímig.
   Egy mentett szakasz ott jelenik meg, ahol az eredeti szakasz tartalma pontosan egyezik
   (így az évfüggő szövegek javítása csak arra az évre vonatkozik, az általános részeké minden évre).
   A régi, elemenkénti mentések (mező: v) továbbra is érvényesek. */
(function(){
const L=document.documentElement.lang||'hu';
const S0={
 hu:{btn:'✎ Szövegek szerkesztése',ok:'Mentés',no:'Mégse',tip:'Kattints a szakaszokba (szaggatott keret). A sáv gombjai formáznak; a „HTML” gomb minden szakasz forrását mutatja.',saved:'Mentve',none:'Nincs változás',fail:'Mentés sikertelen: ',rv:'Visszaállítás',rvq:'Biztosan visszaállítod e nézet eredeti szövegeit? (A nézet összes mentett javítása törlődik.)',html:'HTML',vis:'Szöveg',nopur:'A biztonsági modul (DOMPurify) nem töltődött be, ezért formázott szöveg most nem menthető. Töltsd újra az oldalt.',
  t:{b:'Félkövér',i:'Dőlt',u:'Aláhúzott',h:'Alcím (a szakaszon belül)',p:'Bekezdés',ul:'Felsorolás',ol:'Számozott lista',a:'Hivatkozás',ua:'Hivatkozás törlése',cl:'Formázás törlése',un:'Visszavonás',re:'Újra',ff:'Betűtípus',fs:'Betűméret',fc:'Betűszín'},url:'Hivatkozás címe (https://…):',fams:['Betűtípus','Alap','Talpas','Írógép'],sizes:['Méret','Kicsi','Normál','Nagy','Nagyobb']},
 en:{btn:'✎ Edit texts',ok:'Save',no:'Cancel',tip:'Click into the sections (dashed frame). The bar formats; “HTML” shows the source of every section.',saved:'Saved',none:'No changes',fail:'Save failed: ',rv:'Restore',rvq:'Restore the original texts of this view? (All saved edits of this view are deleted.)',html:'HTML',vis:'Text',nopur:'The safety module (DOMPurify) did not load, so formatted text cannot be saved now. Reload the page.',
  t:{b:'Bold',i:'Italic',u:'Underline',h:'Subheading (within the section)',p:'Paragraph',ul:'Bulleted list',ol:'Numbered list',a:'Link',ua:'Remove link',cl:'Clear formatting',un:'Undo',re:'Redo',ff:'Font',fs:'Font size',fc:'Text colour'},url:'Link address (https://…):',fams:['Font','Default','Serif','Monospace'],sizes:['Size','Small','Normal','Large','Larger']}};
const S=Object.assign({},S0[L]||S0.en,
 {de:{btn:'✎ Texte bearbeiten',ok:'Speichern',no:'Abbrechen',saved:'Gespeichert',none:'Keine Änderungen',fail:'Speichern fehlgeschlagen: '},
  fr:{btn:'✎ Modifier les textes',ok:'Enregistrer',no:'Annuler',saved:'Enregistré',none:'Aucun changement',fail:'Échec : '}}[L]||{});
const SEL='h2,h3,h4,h5,p,li,figcaption,div.jvinfo,div.note';
const TILT='input,select,button,textarea,canvas,svg';
let DB=null, OVR={}, APPLYING=false, EDIT=null, PUR=null, RNG=null;
const nezet=()=>(location.hash.slice(1).split(/[?&]/)[0]||'varos');
const kulcs=v=>L+'__'+v.replace(/[^A-Za-z0-9_-]/g,'_');
const tarolok=()=>['res','page'].map(i=>document.getElementById(i)).filter(e=>e&&e.style.display!=='none'&&e.offsetParent!==null);
const jelolt=c=>[...c.querySelectorAll(SEL)].filter(e=>!e.querySelector('input,select,button,textarea,canvas,svg,table')&&!e.closest('.ac,#edbar'));
const nrm=h=>String(h||'').replace(/ data-ed[a-z]*="[^"]*"/g,'').replace(/ contenteditable="[^"]*"/g,'').replace(/\s+/g,' ').replace(/> </g,'><').trim();
const htxt=h=>(h.dataset.nrm||h.textContent).replace(/\s+/g,' ').trim();
const hash=s=>{ let h=5381; for(let i=0;i<s.length;i++) h=((h<<5)+h+s.charCodeAt(i))|0; return (h>>>0).toString(36); };
const ihtml=ns=>{ const t=document.createElement('div'); ns.forEach(n=>t.appendChild(n.cloneNode(true))); return nrm(t.innerHTML); };
function tiszta(h){ if(PUR) return PUR.sanitize(h,{FORBID_TAGS:['style','form','input','button','select','textarea','script','iframe'],FORBID_ATTR:['style']});
  const d=new DOMParser().parseFromString(h,'text/html'); return (d.body.textContent||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
/* szakaszok: a tároló és a közvetlenül alatta lévő <details> elemek alcímei szerint */
function blokkok(c){ const out=[];
  [c,...c.querySelectorAll(':scope>details')].forEach(par=>{
    const pk=par===c?'':(par.classList.contains('forrasbev')?'#forras›':'#reszl›'); let cur=null; const intro=[];
    [...par.childNodes].forEach(n=>{
      if(n.nodeType===1&&(n.tagName==='H4'||n.tagName==='H3')){ cur={h:n,k:pk+htxt(n),n:[]}; out.push(cur); return; }
      if(n.nodeType===1&&(n.tagName==='SUMMARY'||n.tagName==='H2'||n.tagName==='DETAILS'||n.tagName==='TEXTAREA'||n.id==='rminb'||n.classList.contains('idosik'))){ if(par===c) cur=null; return; }
      if(cur) cur.n.push(n); else if(par!==c) intro.push(n);
    });
    if(par!==c&&intro.some(n=>n.nodeType===1||n.textContent.trim())) out.push({h:null,k:pk+'#bevezeto',n:intro});
  });
  return out; }
const tiltott=b=>b.n.some(n=>n.nodeType===1&&(n.matches(TILT)||n.querySelector(TILT)));
const kesz=(b,id)=>b.n.filter(n=>n.nodeType===1||n.textContent.trim()).length===1&&b.n.find(n=>n.nodeType===1&&n.dataset&&n.dataset.edk===id);
/* régi, elemenkénti mentések */
function alkalmaz1(o){ if(!o.v||!o.v.length) return;
  tarolok().forEach(c=>{ const els=jelolt(c);
    o.v.forEach(x=>{ const el=els.find(e=>e.tagName===x.tag&&e.innerHTML===x.eredeti&&!e.dataset.edk); if(!el) return;
      if(!x.uj){ el.remove(); return; }
      let uj; if(PUR){ const t=document.createElement('template'); t.innerHTML=tiszta(x.uj); uj=[...t.content.childNodes]; }
      else { const n=document.createElement(x.tag); n.textContent=new DOMParser().parseFromString(x.uj,'text/html').body.textContent||''; uj=[n]; }
      uj.forEach(n=>{ if(n.nodeType===1) n.dataset.edk='1'; }); const f=uj.find(n=>n.nodeType===1); if(f) f.dataset.edorig=x.eredeti;
      el.replaceWith(...uj); }); }); }
/* új, szakaszonkénti mentések */
function alkalmaz2(o){ if(!o.s||!o.s.length||!PUR) return;
  tarolok().forEach(c=>{ const bl=blokkok(c);
    o.s.forEach(r=>{ const b=bl.find(x=>x.k===r.k&&!x.done&&(kesz(x,r.id)||ihtml(x.n)===r.o)); if(!b) return; b.done=1;
      if(kesz(b,r.id)) return;
      const w=document.createElement('div'); w.className='edsec'; w.dataset.edk=r.id; w.innerHTML=tiszta(r.uj||'');
      if(b.h) b.h.after(w); else b.n[0].before(w);
      b.n.forEach(n=>n.remove());
      if(b.h&&typeof r.hu==='string'){ if(r.hu===''){ b.h.remove(); } else { b.h.dataset.nrm=b.h.dataset.nrm||b.h.textContent.trim(); b.h.dataset.edh='1'; b.h.innerHTML=tiszta(r.hu); } }
      if(!w.innerHTML.trim()) w.remove(); }); }); }
function alkalmaz(){ if(EDIT) return; const o=OVR[kulcs(nezet())]; if(!o) return;
  APPLYING=true; try{ alkalmaz1(o); alkalmaz2(o); } finally{ setTimeout(()=>{APPLYING=false;},0); } }
function figyel(){ ['res','page'].forEach(i=>{ const c=document.getElementById(i); if(!c) return;
  new MutationObserver(()=>{ if(!APPLYING&&!EDIT){ clearTimeout(c._edt); c._edt=setTimeout(alkalmaz,30); } }).observe(c,{childList:true}); }); }
/* sáv */
const GOMBOK=[['b','bold','<b>B</b>'],['i','italic','<i>I</i>'],['u','underline','<u>U</u>'],['h','formatBlock:h4','H'],['p','formatBlock:p','¶'],['ul','insertUnorderedList','•≡'],['ol','insertOrderedList','1.≡'],['a','link','🔗'],['ua','unlink','⛓'],['cl','removeFormat','T̸'],['un','undo','↶'],['re','redo','↷']];
const FAMS=['','Inter, system-ui, sans-serif','Georgia, "Times New Roman", serif','ui-monospace, Menlo, Consolas, monospace'];
function bar(){
  let b=document.getElementById('edbar'); if(b) return b;
  b=document.createElement('div'); b.id='edbar';
  b.innerHTML=`<div class="edtools"></div><div class="edrow"><span class="edtip"></span><button class="ht"></button><button class="ok"></button><button class="no"></button><button class="rv"></button></div>`;
  const tl=b.querySelector('.edtools');
  GOMBOK.forEach(([k,c,lab])=>{ const g=document.createElement('button'); g.type='button'; g.className='edt'; g.innerHTML=lab; g.title=S.t[k]; g.dataset.c=c;
    g.addEventListener('mousedown',e=>e.preventDefault()); g.addEventListener('click',()=>parancs(c)); tl.appendChild(g); });
  const ff=document.createElement('select'); ff.title=S.t.ff; S.fams.forEach((n,i)=>ff.add(new Option(n,FAMS[i])));
  ff.onchange=()=>{ if(ff.value) parancs('fontName',ff.value); ff.selectedIndex=0; }; tl.appendChild(ff);
  const fs=document.createElement('select'); fs.title=S.t.fs; S.sizes.forEach((n,i)=>fs.add(new Option(n,i?String(i+1):'')));
  fs.onchange=()=>{ if(fs.value) parancs('fontSize',fs.value); fs.selectedIndex=0; }; tl.appendChild(fs);
  const fc=document.createElement('input'); fc.type='color'; fc.value='#c0703f'; fc.title=S.t.fc; fc.onchange=()=>parancs('foreColor',fc.value); tl.appendChild(fc);
  b.querySelector('.edtip').textContent=S.tip; b.querySelector('.ok').textContent=S.ok; b.querySelector('.no').textContent=S.no; b.querySelector('.rv').textContent=S.rv; b.querySelector('.ht').textContent=S.html;
  document.body.appendChild(b); return b;
}
document.addEventListener('selectionchange',()=>{ if(!EDIT||EDIT.html) return; const s=getSelection(); if(!s.rangeCount) return;
  const n=s.anchorNode, e=n&&(n.nodeType===1?n:n.parentElement); if(e&&e.closest('.edsec[contenteditable=true],.edh-on')) RNG=s.getRangeAt(0).cloneRange(); });
function vissza(){ if(!RNG) return null; const n=RNG.startContainer, e=(n.nodeType===1?n:n.parentElement).closest('[contenteditable=true]'); if(!e) return null;
  e.focus(); const s=getSelection(); s.removeAllRanges(); s.addRange(RNG); return e; }
function parancs(c,v){ if(!EDIT||EDIT.html) return; const e=vissza(); if(!e) return;
  let [cmd,arg]=c.split(':'); if(arg) v='<'+arg+'>';
  if(e.classList.contains('edh-on')&&!/^(bold|italic|underline|removeFormat|undo|redo|foreColor|fontName|fontSize|link|unlink)$/.test(cmd)) return;
  if(cmd==='link'){ const u=prompt(S.url,'https://'); if(!u||!/^(https?:\/\/|#|mailto:)/i.test(u.trim())) return; e.focus(); const s=getSelection(); s.removeAllRanges(); s.addRange(RNG);
    document.execCommand('createLink',false,u.trim()); e.querySelectorAll('a[href]').forEach(a=>{ if(/^https?:/i.test(a.getAttribute('href'))){ a.target='_blank'; a.rel='noopener'; } }); return; }
  document.execCommand('styleWithCSS',false,false); document.execCommand(cmd,false,v);
  const s=getSelection(); if(s.rangeCount) RNG=s.getRangeAt(0).cloneRange(); }
const szep=h=>h.replace(/(<\/(p|li|h3|h4|h5|ul|ol|table|tr|thead|tbody|div|figure|figcaption)>)/g,'$1\n').replace(/(<(ul|ol|table|thead|tbody|tr)( [^>]*)?>)/g,'$1\n').replace(/(<br\s*\/?>)/g,'$1\n').replace(/\n{2,}/g,'\n').trim();
function htmlBe(){ EDIT.bl.forEach(b=>{ const t=document.createElement('textarea'); t.className='edsrc'; t.spellcheck=false; t.value=szep(b.w.innerHTML);
  b.w.style.display='none'; b.w.after(t); t.style.height=Math.min(600,Math.max(70,t.scrollHeight+8))+'px'; b.t=t; });
  EDIT.html=true; document.getElementById('edbar').classList.add('ed-html'); document.querySelector('#edbar .ht').textContent=S.vis; }
function htmlKi(){ EDIT.bl.forEach(b=>{ if(!b.t) return; b.w.innerHTML=PUR?tiszta(b.t.value):b.w.innerHTML; b.w.style.display=''; b.t.remove(); b.t=null; });
  EDIT.html=false; const bb=document.getElementById('edbar'); if(bb){ bb.classList.remove('ed-html'); bb.querySelector('.ht').textContent=S.html; } }
function indit(){
  if(EDIT) return; const cs=tarolok(); if(!cs.length) return;
  document.body.classList.add('ed-szerk'); const bl=[];
  cs.forEach(c=>blokkok(c).forEach(b=>{ if(tiltott(b)) return; if(!b.h&&!b.n.length) return;
    const o=OVR[kulcs(nezet())]; let w=null, id=null, orig;
    const egy=b.n.filter(n=>n.nodeType===1||n.textContent.trim());
    if(egy.length===1&&egy[0].classList&&egy[0].classList.contains('edsec')){ w=egy[0]; id=w.dataset.edk||null; }
    if(id){ const r=((o&&o.s)||[]).find(x=>x.id===id); orig=r?r.o:nrm(w.innerHTML); }
    else { if(!w){ w=document.createElement('div'); w.className='edsec'; if(b.h) b.h.after(w); else b.n[0].before(w); b.n.forEach(n=>w.appendChild(n)); } orig=nrm(w.innerHTML); }
    w.contentEditable='true'; if(b.h){ b.h.contentEditable='true'; b.h.classList.add('edh-on'); }
    bl.push({w,h:b.h,k:b.k,o:orig,id,wo:nrm(w.innerHTML),ho:b.h?nrm(b.h.innerHTML):null}); }));
  EDIT={v:nezet(),cs,bl,html:false};
  cs.forEach(c=>c.classList.add('edit-on'));
  const b=bar(); b.style.display='flex';
  b.querySelector('.ok').onclick=ment; b.querySelector('.no').onclick=()=>{ zar(); location.reload(); };
  b.querySelector('.ht').onclick=()=>{ if(!PUR) return toast(S.nopur); EDIT.html?htmlKi():htmlBe(); };
  b.querySelector('.rv').onclick=async()=>{ if(!confirm(S.rvq)) return; try{ await DB.doc('panelszoveg/'+kulcs(EDIT.v)).delete(); }catch(e){} zar(); location.reload(); };
  if(!PUR) toast(S.nopur);
}
function zar(){ if(!EDIT) return; if(EDIT.html) htmlKi();
  EDIT.bl.forEach(b=>{ b.w.removeAttribute('contenteditable');
    if(b.h){ b.h.removeAttribute('contenteditable'); b.h.classList.remove('edh-on'); if(b.h.isConnected&&!b.h.textContent.trim()) b.h.remove(); }
    if(!b.w.dataset.edk) b.w.replaceWith(...b.w.childNodes); else if(!b.w.innerHTML.trim()) b.w.remove(); });
  EDIT.cs.forEach(c=>c.classList.remove('edit-on')); document.body.classList.remove('ed-szerk');
  const b=document.getElementById('edbar'); if(b) b.style.display='none'; EDIT=null; RNG=null; }
async function ment(){
  if(!PUR) return toast(S.nopur);
  if(EDIT.html) htmlKi();
  const k=kulcs(EDIT.v), regi=OVR[k]||{}, m=new Map((regi.s||[]).map(r=>[r.id,r])); let n=0;
  EDIT.bl.forEach(b=>{
    const uj=nrm(b.w.innerHTML), hu=b.h?(b.h.isConnected&&b.h.textContent.trim()?nrm(b.h.innerHTML):''):null;
    const chW=uj!==b.wo, chH=b.h&&hu!==b.ho; if(!chW&&!chH) return;
    const id=b.id||(b.k+'|'+hash(b.o)), elozo=m.get(id)||{};
    const r={id,k:b.k,o:b.o,uj:tiszta(b.w.innerHTML)};
    if(b.h&&(chH||typeof elozo.hu==='string')) r.hu=hu===''?'':tiszta(b.h.innerHTML);
    else if(typeof elozo.hu==='string') r.hu=elozo.hu;
    m.set(id,r); b.w.dataset.edk=id; if(b.h&&typeof r.hu==='string'&&r.hu){ b.h.dataset.nrm=b.h.dataset.nrm||b.k.replace(/^#[a-z]+›/,''); b.h.dataset.edh='1'; } n++; });
  if(!n){ zar(); return toast(S.none); }
  const doc={lang:L,nezet:EDIT.v,v:regi.v||[],s:[...m.values()],ido:new Date().toISOString()};
  try{ await DB.doc('panelszoveg/'+k).set(doc); OVR[k]=doc; zar(); toast(S.saved); }
  catch(e){ toast(S.fail+(e&&e.message||e)); }
}
function toast(t){ const d=document.createElement('div'); d.className='edtoast'; d.textContent=t; document.body.appendChild(d); setTimeout(()=>d.remove(),3200); }
function stilus(){ const st=document.createElement('style'); st.textContent=`#edbtn{display:none;margin:6px 16px 0;font:600 11.5px Inter,sans-serif;padding:5px 10px;border-radius:12px;border:1px solid var(--accent);background:transparent;color:var(--accent);cursor:pointer}
body.ed-owner #edbtn{display:inline-block}
.edit-on .edsec[contenteditable=true]{outline:1px dashed #c0703f;outline-offset:3px;min-height:1.4em;cursor:text;margin:2px 0}
.edit-on .edh-on{outline:1px dashed #8a6d3b;outline-offset:3px;cursor:text}
.edit-on textarea.edsrc{display:block;width:100%;box-sizing:border-box;font:12px/1.45 ui-monospace,Menlo,Consolas,monospace;border:1px solid #c0703f;border-radius:6px;padding:6px;margin:4px 0;background:#fffdf8;color:#222;resize:vertical}
#edbar{display:none;position:fixed;left:50%;bottom:12px;transform:translateX(-50%);z-index:9999;flex-direction:column;gap:6px;background:#222;color:#fff;padding:8px 12px;border-radius:14px;font:12px Inter,sans-serif;box-shadow:0 4px 18px rgba(0,0,0,.3);max-width:94vw}
#edbar .edtools,#edbar .edrow{display:flex;flex-wrap:wrap;gap:5px;align-items:center}
#edbar.ed-html .edtools{opacity:.35;pointer-events:none}
#edbar .edt{min-width:28px;height:26px;padding:0 7px;border-radius:7px;border:1px solid #555;background:#333;color:#fff;font:13px Inter,sans-serif;cursor:pointer}
#edbar .edt:hover{background:#444}
#edbar select{height:26px;border-radius:7px;border:1px solid #555;background:#333;color:#fff;font:12px Inter,sans-serif}
#edbar input[type=color]{width:30px;height:26px;border:1px solid #555;border-radius:7px;background:#333;padding:1px;cursor:pointer}
#edbar .edrow button{font:600 11.5px Inter,sans-serif;padding:4px 10px;border-radius:10px;border:0;cursor:pointer}
#edbar .ok{background:#c0703f;color:#fff}#edbar .ht{background:#eee;color:#222}#edbar .rv{background:transparent;color:#ddd;text-decoration:underline}
#edbar .edtip{max-width:520px;color:#ddd}
.edtoast{position:fixed;left:50%;bottom:96px;transform:translateX(-50%);background:#222;color:#fff;padding:6px 12px;border-radius:10px;font:12px Inter,sans-serif;z-index:9999;max-width:80vw}`; document.head.appendChild(st); }
function gomb(){ const a=document.getElementById('jvadmin'); const b=document.createElement('button'); b.id='edbtn'; b.textContent=S.btn; b.title=S.tip; b.onclick=()=>EDIT?null:indit();
  if(a) a.after(b); else document.body.appendChild(b); }
function dompurify(){ return new Promise(res=>{ const s=document.createElement('script'); s.src='https://cdn.jsdelivr.net/npm/dompurify@3.5.0/dist/purify.min.js'; s.onload=()=>{PUR=window.DOMPurify||null;res();}; s.onerror=()=>res(); document.head.appendChild(s); setTimeout(res,8000); }); }
document.addEventListener('keydown',e=>{ if(EDIT&&e.key==='Enter'&&e.target.closest&&e.target.closest('.edh-on')) e.preventDefault(); },true);
document.addEventListener('click',e=>{ if(EDIT) return; const im=e.target.closest&&e.target.closest('.edsec img'); if(im&&!im.onclick&&typeof hbZoom==='function') hbZoom(im.src); });
stilus(); gomb(); figyel();
window.addEventListener('hashchange',()=>{ if(EDIT) zar(); });
if(window.claude&&window.claude.use){
  window.claude.use('db').then(async db=>{ if(!db) return; DB=db; await dompurify();
    try{ db.collection('panelszoveg').onSnapshot(sn=>{ OVR={}; (sn.docs||sn).forEach(d=>{ const v=d.data?d.data():d; if(v&&v.lang&&v.nezet) OVR[v.lang+'__'+v.nezet.replace(/[^A-Za-z0-9_-]/g,'_')]=v; }); alkalmaz(); }); }catch(e){}
    try{ const u=await window.claude.use('user'); if(u&&u.isOwner&&await u.isOwner()) document.body.classList.add('ed-owner'); }catch(e){}
  }).catch(()=>{});
}
})();
