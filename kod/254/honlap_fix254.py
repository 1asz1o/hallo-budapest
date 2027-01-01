# 254 – szerkezet-szerkesztő a szerzői szerkesztőben (csak a tulajdonosnak):
#   a jobb oldali panel szakaszainál: mozgatás fel/le, csukható (alapból csukva vagy nyitva), rejtés,
#   több szakasz közös csukható blokkba vonása saját fejléccel. Mentés a „panelszoveg” gyűjteménybe (mező: sz),
#   nyelvenként és nézetenként; minden látogatónál így jelenik meg.
#   Ezen felül: a claude.ai a prompt()/confirm() ablakot letiltja, ezért a hivatkozás címe a szerkesztősávba írható,
#   a visszaállítás két kattintással megy. Négy nyelv.
# Használat: python3 honlap_fix254.py <régi oldalak könyvtára> <új oldalak könyvtára>
import os, shutil, sys
SRC, DST = sys.argv[1], sys.argv[2]
if os.path.exists(DST): shutil.rmtree(DST)

def rep(s, a, b, tag):
    assert s.count(a) == 1, (tag, s.count(a)); return s.replace(a, b)

# ---------- fő szkript: elrendezés (nrmRun) ----------
SZK_FUN = r"""/* 254: a szerző által beállított szerkezet (sorrend, csukhatóság, rejtés, blokkok) – a szerkesztő menti, itt alkalmazzuk */
function hbSzkKibont(root){ if(!root) return;
  root.querySelectorAll(':scope>details.edblokk').forEach(d=>{ d.querySelector(':scope>summary')?.remove(); d.replaceWith(...d.childNodes); });
  root.querySelectorAll(':scope>details.edcsuk').forEach(d=>{ d.querySelector(':scope>summary')?.remove(); d.replaceWith(...d.childNodes); }); }
function hbSzkEpit(SQ){
  const cfg=(typeof window.HB_SZK==='function'&&window.HB_SZK())||{};
  const db={}; SQ.forEach(s=>{ const t=(s.h.dataset.nrm||s.h.textContent).replace(/\s+/g,' ').trim(); db[t]=(db[t]||0)+1; s.h.dataset.szk=db[t]>1?t+' #'+db[t]:t; });
  const kk=s=>s.h.dataset.szk, bk=s=>((cfg.blokk&&cfg.blokk[kk(s)])||'').trim();
  let L=SQ.slice();
  if(cfg.rend&&cfg.rend.length){ const pos=new Map(cfg.rend.map((k,i)=>[k,i])); const known=L.filter(s=>pos.has(kk(s))).sort((a,b)=>pos.get(kk(a))-pos.get(kk(b))); let j=0; L=L.map(s=>pos.has(kk(s))?known[j++]:s); }
  const kesz=new Set(), M=[]; L.forEach(s=>{ const b=bk(s); if(!b){ M.push(s); return; } if(kesz.has(b)) return; kesz.add(b); L.forEach(t=>{ if(bk(t)===b) M.push(t); }); });
  const fr=document.createDocumentFragment(); let blk=null, bnev='';
  M.forEach(s=>{ const k=kk(s), rejt=!!(cfg.rejt&&cfg.rejt[k]), cs=cfg.csuk&&cfg.csuk[k], bn=bk(s);
    s.n.forEach(x=>{ if(x.nodeType===1) x.classList.toggle('edrejt',rejt); });
    let host=fr;
    if(bn){ if(bn!==bnev){ blk=document.createElement('details'); blk.className='edblokk'; blk.open=!!(cfg.bnyit&&cfg.bnyit[bn]); const sm=document.createElement('summary'); sm.textContent=bn; blk.appendChild(sm); fr.appendChild(blk); bnev=bn; } host=blk; }
    else { blk=null; bnev=''; }
    if(cs){ const d=document.createElement('details'); d.className='edcsuk'+(rejt?' edrejt':''); d.open=cs===2; const sm=document.createElement('summary'); sm.innerHTML=s.h.innerHTML; d.appendChild(sm); s.n.forEach(x=>d.appendChild(x)); host.appendChild(d); }
    else s.n.forEach(x=>host.appendChild(x)); });
  fr.querySelectorAll('details.edblokk').forEach(b=>{ if(![...b.children].some(x=>x.tagName!=='SUMMARY'&&!x.classList.contains('edrejt'))) b.classList.add('edrejt'); });
  return fr; }
function nrmRun(full){"""

MAIN = [
 ("function nrmRun(full){", SZK_FUN, 'függvények'),
 ("let open=false; res.querySelectorAll(':scope>details.reszl').forEach(d=>{ open=open||d.open; d.querySelector(':scope>summary')?.remove(); d.replaceWith(...d.childNodes); });",
  "let open=false; res.querySelectorAll(':scope>details.reszl').forEach(d=>{ open=open||d.open; d.querySelector(':scope>summary')?.remove(); d.replaceWith(...d.childNodes); }); hbSzkKibont(res);", 'kibontás'),
 ("  const fr=document.createDocumentFragment(), put=k=>G[k].forEach(s=>s.n.forEach(x=>fr.appendChild(x)));\n  ['mit','ev','fo'].forEach(put);\n  put('reszl');   // 252: nincs közös legördülő; a szakaszok saját címükkel, nyitva (a csukhatóságról a szerző dönt)\n  ['abra','korl','kapcs'].forEach(put);",
  "  const fr=hbSzkEpit(['mit','ev','fo','reszl','abra','korl','kapcs'].flatMap(k=>G[k]));   // 254: alapsorrend, a szerző beállításaival (szerkesztő → Szerkezet)", 'építés'),
]

# ---------- szerkesztő ----------
SZK_ED = r"""/* 254: szerkezet – a jobb oldali panel szakaszai (felső szintű alcímek) */
window.HB_SZK=()=>{ const o=OVR[kulcs(nezet())]; return (o&&o.sz)||null; };
function szkSum(){ document.querySelectorAll('#res details.edcsuk').forEach(d=>{ const h=d.querySelector(':scope>h4'), sm=d.querySelector(':scope>summary'); if(h&&sm&&sm.innerHTML!==h.innerHTML) sm.innerHTML=h.innerHTML; }); }
function szkSecs(){ const r=document.getElementById('res'); const out=[]; if(!r) return out; let cur=null;
  [...r.childNodes].forEach(n=>{ if(n.nodeType===1&&n.classList.contains('edszk')){ cur={strip:n,nodes:[n]}; out.push(cur); return; }
    if(n.nodeType===1&&(n.tagName==='H2'||n.id==='rminb'||n.classList.contains('idosik')||n.classList.contains('forrasbev'))){ cur=null; return; }
    if(cur) cur.nodes.push(n); });
  return out; }
function szkJel(sec){ const sz=EDIT.sz, k=sec.strip.dataset.k, h=sec.nodes.find(n=>n.nodeType===1&&n.tagName==='H4');
  const cs=sz.csuk[k], rj=!!sz.rejt[k], bn=sz.blokk[k]||'';
  const q=c=>sec.strip.querySelector(c); q('.cs').checked=!!cs; q('.ny').checked=cs===2; q('.ny').disabled=!cs; q('.rj').checked=rj; q('.bl').value=bn;
  q('.bny').checked=!!(bn&&sz.bnyit[bn]); q('.bnyl').style.display=bn?'':'none';
  if(h){ h.classList.toggle('edszk-csuk',!!cs); }
  sec.nodes.forEach(n=>{ if(n.nodeType===1&&n!==sec.strip) n.classList.toggle('edrejt',rj); });
  sec.strip.classList.toggle('edszk-rj',rj); sec.strip.dataset.blokk=bn; }
function szkLista(){ let dl=document.getElementById('edszkbl'); if(!dl){ dl=document.createElement('datalist'); dl.id='edszkbl'; document.body.appendChild(dl); }
  dl.innerHTML=[...new Set(Object.values(EDIT.sz.blokk).filter(Boolean))].map(v=>`<option value="${v.replace(/"/g,'&quot;')}">`).join(''); }
function szkBe(){ const r=document.getElementById('res'); if(!r||r.style.display==='none'||!r.offsetParent) return;
  const o=OVR[kulcs(nezet())], sz=JSON.parse(JSON.stringify((o&&o.sz)||{}));
  ['csuk','rejt','blokk','bnyit'].forEach(x=>{ sz[x]=sz[x]||{}; }); EDIT.sz=sz; EDIT.sz0=JSON.stringify((o&&o.sz)||null);
  [...r.children].filter(x=>x.tagName==='H4').forEach(h=>{ const d=document.createElement('div'); d.className='edszk'; d.contentEditable='false'; d.dataset.k=h.dataset.szk||htxt(h);
    d.innerHTML=`<button type="button" class="fel" title="${S.sz.fel}">▲</button><button type="button" class="le" title="${S.sz.le}">▼</button>`+
      `<label title="${S.sz.csukt}"><input type="checkbox" class="cs"> ${S.sz.csuk}</label><label title="${S.sz.nyitt}"><input type="checkbox" class="ny"> ${S.sz.nyit}</label>`+
      `<label title="${S.sz.rejtt}"><input type="checkbox" class="rj"> ${S.sz.rejt}</label>`+
      `<input type="text" class="bl" list="edszkbl" placeholder="${S.sz.blokk}" title="${S.sz.blokkt}"><label class="bnyl" title="${S.sz.bnyitt}"><input type="checkbox" class="bny"> ${S.sz.bnyit}</label>`;
    h.before(d); });
  szkSecs().forEach(szkJel); szkLista(); EDIT.rend0=szkSecs().map(s=>s.strip.dataset.k).join('\u0001');
  r.addEventListener('click',szkKatt); r.addEventListener('change',szkVal); r.addEventListener('input',szkVal); }
function szkKatt(e){ if(!EDIT||!EDIT.sz) return; const b=e.target.closest('.edszk button'); if(!b) return; e.preventDefault();
  const ss=szkSecs(), i=ss.findIndex(s=>s.strip===b.closest('.edszk')); if(i<0) return;
  if(b.classList.contains('fel')&&i>0){ const t=ss[i-1].strip; ss[i].nodes.forEach(n=>t.before(n)); }
  else if(b.classList.contains('le')&&i<ss.length-1){ const nx=ss[i+1].nodes, t=nx[nx.length-1]; ss[i].nodes.slice().reverse().forEach(n=>t.after(n)); }
  b.closest('.edszk').scrollIntoView({block:'nearest'}); }
function szkVal(e){ if(!EDIT||!EDIT.sz) return; const st=e.target.closest('.edszk'); if(!st) return; const k=st.dataset.k, sz=EDIT.sz, q=c=>st.querySelector(c);
  if(e.target.classList.contains('cs')||e.target.classList.contains('ny')){ if(q('.cs').checked) sz.csuk[k]=q('.ny').checked?2:1; else delete sz.csuk[k]; }
  else if(e.target.classList.contains('rj')){ if(q('.rj').checked) sz.rejt[k]=1; else delete sz.rejt[k]; }
  else if(e.target.classList.contains('bl')){ const v=q('.bl').value.trim(); if(v) sz.blokk[k]=v; else delete sz.blokk[k]; if(e.type==='change'){ szkLista(); szkCsoport(); szkSecs().forEach(szkJel); return; } }
  else if(e.target.classList.contains('bny')){ const v=(sz.blokk[k]||'').trim(); if(v){ if(q('.bny').checked) sz.bnyit[v]=true; else delete sz.bnyit[v]; szkSecs().forEach(szkJel); return; } }
  else return;
  const sec=szkSecs().find(s=>s.strip===st); if(sec) szkJel(sec); }
function szkCsoport(){ const ss=szkSecs(); if(ss.length<2) return; const bk=x=>(EDIT.sz.blokk[x.strip.dataset.k]||'').trim();
  const kesz=new Set(), M=[]; ss.forEach(x=>{ const b=bk(x); if(!b){ M.push(x); return; } if(kesz.has(b)) return; kesz.add(b); ss.forEach(t=>{ if(bk(t)===b) M.push(t); }); });
  if(M.every((x,i)=>x===ss[i])) return; const elo=ss[0].strip.previousSibling, par=ss[0].strip.parentNode, fr=document.createDocumentFragment();
  M.forEach(x=>x.nodes.forEach(n=>fr.appendChild(n))); if(elo) elo.after(fr); else par.prepend(fr); }
function rendOssze(uj,regi){ if(!regi||!regi.length) return uj; const vis=new Set(uj), out=uj.slice(); let prev=null;
  regi.forEach(k=>{ if(vis.has(k)){ prev=k; return; } if(out.includes(k)) return; const i=prev===null?-1:out.indexOf(prev); out.splice(i+1,0,k); prev=k; }); return out; }
function szkAllapot(){ if(!EDIT||!EDIT.sz) return undefined; const sz=JSON.parse(JSON.stringify(EDIT.sz)); const rend=szkSecs().map(s=>s.strip.dataset.k);
  if(rend.join('\u0001')!==EDIT.rend0||(sz.rend&&sz.rend.length)) sz.rend=rendOssze(rend,sz.rend);
  const nevek=new Set(Object.values(sz.blokk)); Object.keys(sz.bnyit).forEach(n=>{ if(!nevek.has(n)) delete sz.bnyit[n]; });
  ['csuk','rejt','blokk','bnyit'].forEach(x=>{ if(!Object.keys(sz[x]).length) delete sz[x]; });
  if(sz.rend&&!sz.rend.length) delete sz.rend;
  return Object.keys(sz).length?sz:null; }
function szkKi(){ const r=document.getElementById('res'); if(r){ r.removeEventListener('click',szkKatt); r.removeEventListener('change',szkVal); r.removeEventListener('input',szkVal); }
  document.querySelectorAll('#res .edszk').forEach(d=>d.remove()); document.querySelectorAll('#res h4.edszk-csuk').forEach(h=>h.classList.remove('edszk-csuk'));
  document.getElementById('edszkbl')?.remove(); }
/* a claude.ai a prompt()-ot letiltja: a hivatkozás címe a sávba írható */
function urlKer(){ return new Promise(res=>{ const b=bar(); let row=b.querySelector('.edurl');
  if(!row){ row=document.createElement('div'); row.className='edrow edurl'; row.innerHTML=`<span>${S.url}</span><input type="text" value="https://"><button type="button" class="uok"></button><button type="button" class="uno"></button>`; b.appendChild(row); }
  row.querySelector('.uok').textContent=S.ok; row.querySelector('.uno').textContent=S.no; row.style.display='flex';
  const inp=row.querySelector('input'); inp.value='https://'; inp.focus(); inp.select();
  const vege=v=>{ row.style.display='none'; inp.onkeydown=null; res(v); };
  row.querySelector('.uok').onclick=()=>vege(inp.value); row.querySelector('.uno').onclick=()=>vege(null);
  inp.onkeydown=e=>{ if(e.key==='Enter'){ e.preventDefault(); vege(inp.value); } else if(e.key==='Escape'){ e.preventDefault(); vege(null); } }; }); }
let DB=null, OVR={}, APPLYING=false, EDIT=null, PUR=null, RNG=null;"""

SZK_CSS = r"""
.edrejt{display:none!important}
body.ed-szerk .edrejt{display:revert!important;opacity:.4}
#res details.edcsuk{margin:22px 0 6px}
#res details.edcsuk>summary{cursor:pointer;font-weight:700;font-size:13.5px;padding:2px 0}
#res details.edcsuk>h4{display:none}
#res details.edcsuk[open]>summary{margin-bottom:6px}
#res details.edblokk{margin:14px 0 8px;border-top:1px solid rgba(128,128,128,.3);padding-top:6px}
#res details.edblokk>summary{cursor:pointer;font:600 14px Inter,sans-serif;padding:4px 0}
#res details.edblokk>h4:first-of-type{margin-top:10px}
#res details.edblokk[open]>summary{margin-bottom:6px}
.edszk{display:flex;flex-wrap:wrap;gap:4px 8px;align-items:center;margin:14px 0 2px;padding:4px 6px;border:1px solid #c0703f;border-radius:8px;background:rgba(192,112,63,.08);font:11.5px Inter,sans-serif;user-select:none}
.edszk button{min-width:24px;height:22px;border:1px solid #c0703f;border-radius:6px;background:transparent;color:inherit;cursor:pointer;font:11px Inter,sans-serif}
.edszk button:hover{background:rgba(192,112,63,.2)}
.edszk label{display:inline-flex;gap:3px;align-items:center;cursor:pointer}
.edszk input[type=text]{width:150px;height:22px;border:1px solid #c0703f;border-radius:6px;background:transparent;color:inherit;font:11.5px Inter,sans-serif;padding:0 6px}
.edszk.edszk-rj{opacity:.75;border-style:dashed}
.edszk[data-blokk]:not([data-blokk=""])::after{content:'▣ ' attr(data-blokk);font-weight:600;color:#c0703f}
h4.edszk-csuk::before{content:'▸ ';color:#c0703f}
#edbar .edurl{display:none}
#edbar .edurl input{flex:1;min-width:220px;height:24px;border-radius:7px;border:1px solid #555;background:#333;color:#fff;font:12px Inter,sans-serif;padding:0 6px}
#edbar .edurl .uok{background:#c0703f;color:#fff}#edbar .edurl .uno{background:#eee;color:#222}"""

ED = [
 ("let DB=null, OVR={}, APPLYING=false, EDIT=null, PUR=null, RNG=null;", SZK_ED, 'szerkezet-függvények'),
 ("  [c,...c.querySelectorAll(':scope>details:not(.fkb)')].forEach(par=>{\n    const pk=par===c?'':(par.classList.contains('forrasbev')?'#forras›':'#reszl›');",
  "  [c,...c.querySelectorAll(':scope>details:not(.fkb), :scope>details.edblokk>details.edcsuk')].forEach(par=>{\n    const pk=(par===c||par.classList.contains('edcsuk')||par.classList.contains('edblokk'))?'':(par.classList.contains('forrasbev')?'#forras›':'#reszl›');", 'blokkok'),
 ("      if(!w.innerHTML.trim()) w.remove(); }); }); }\nfunction alkalmaz(){",
  "      if(!w.innerHTML.trim()) w.remove(); }); });\n  szkSum(); }\nfunction alkalmaz(){", 'összegzés'),
 ("OVR[v.lang+'__'+v.nezet.replace(/[^A-Za-z0-9_-]/g,'_')]=v; }); alkalmaz(); });",
  "OVR[v.lang+'__'+v.nezet.replace(/[^A-Za-z0-9_-]/g,'_')]=v; }); alkalmaz(); if(!EDIT){ try{ nrmRun(true); }catch(e){} } });", 'pillanatkép'),
 ("  if(EDIT) return; const cs=tarolok(); if(!cs.length) return;",
  "  if(EDIT) return; const cs=tarolok(); if(!cs.length) return;\n  hbSzkKibont(document.getElementById('res'));", 'indít-kibont'),
 ("  EDIT={v:nezet(),cs,bl,html:false};",
  "  EDIT={v:nezet(),cs,bl,html:false};\n  szkBe();", 'indít-szerkezet'),
 ("function zar(){ if(!EDIT) return; if(EDIT.html) htmlKi();",
  "function zar(){ if(!EDIT) return; if(EDIT.html) htmlKi(); szkKi();", 'zár-ki'),
 ("  const b=document.getElementById('edbar'); if(b) b.style.display='none'; EDIT=null; RNG=null; }",
  "  const b=document.getElementById('edbar'); if(b) b.style.display='none'; EDIT=null; RNG=null;\n  try{ nrmRun(true); }catch(e){} }", 'zár-újraépít'),
 ("  if(!PUR) return toast(S.nopur);\n  if(EDIT.html) htmlKi();\n  const k=kulcs(EDIT.v)",
  "  if(!PUR&&EDIT.bl.some(b=>nrm(b.w.innerHTML)!==b.wo||(b.h&&nrm(b.h.innerHTML)!==b.ho))) return toast(S.nopur);   // 254: szerkezet DOMPurify nélkül is menthető\n  if(EDIT.html) htmlKi();\n  const k=kulcs(EDIT.v)", 'ment-pur'),
 ("  if(EDIT.html) htmlKi();\n  const k=kulcs(EDIT.v)",
  "  if(EDIT.html) htmlKi();\n  const szUj=szkAllapot();\n  const k=kulcs(EDIT.v)", 'ment-szerkezet'),
 ("  if(!n){ zar(); return toast(S.none); }",
  "  const szCh=szUj!==undefined&&JSON.stringify(szUj)!==EDIT.sz0;\n  if(!n&&!szCh){ zar(); return toast(S.none); }", 'ment-változás'),
 ("  const doc={lang:L,nezet:EDIT.v,v:regi.v||[],s:[...m.values()],ido:new Date().toISOString()};",
  "  const doc={lang:L,nezet:EDIT.v,v:regi.v||[],s:[...m.values()],sz:(szUj!==undefined?szUj:(regi.sz||null)),ido:new Date().toISOString()};", 'ment-doc'),
 ("b.querySelector('.rv').onclick=async()=>{ if(!confirm(S.rvq)) return;",
  "b.querySelector('.rv').onclick=async()=>{ const rvb=b.querySelector('.rv'); if(!rvb.dataset.biztos){ rvb.dataset.biztos='1'; rvb.textContent=S.rvq2; setTimeout(()=>{ delete rvb.dataset.biztos; rvb.textContent=S.rv; },5000); return; }", 'visszaállítás'),
 ("  if(cmd==='link'){ const u=prompt(S.url,'https://'); if(!u||!/^(https?:\\/\\/|#|mailto:)/i.test(u.trim())) return; e.focus(); const s=getSelection(); s.removeAllRanges(); s.addRange(RNG);\n    document.execCommand('createLink',false,u.trim()); e.querySelectorAll('a[href]').forEach(a=>{ if(/^https?:/i.test(a.getAttribute('href'))){ a.target='_blank'; a.rel='noopener'; } }); return; }",
  "  if(cmd==='link'){ const R0=RNG; urlKer().then(u=>{ if(!u||!/^(https?:\\/\\/|#|mailto:)/i.test(u.trim())) return; RNG=R0; const e2=vissza(); if(!e2) return;\n    document.execCommand('createLink',false,u.trim()); e2.querySelectorAll('a[href]').forEach(a=>{ if(/^https?:/i.test(a.getAttribute('href'))){ a.target='_blank'; a.rel='noopener'; } }); }); return; }", 'hivatkozás'),
 (".edtoast{position:fixed", SZK_CSS.strip() + "\n.edtoast{position:fixed", 'stílus'),
]
# szövegek: magyar és angol (a német és a francia oldal az angolt használja e kiegészítésekhez)
HU_TIP_OLD = "tip:'Kattints a szakaszokba (szaggatott keret). A sáv gombjai formáznak; a „HTML” gomb minden szakasz forrását mutatja.'"
HU_TIP_NEW = ("tip:'Kattints a szakaszokba (szaggatott keret). A sáv gombjai formáznak; a „HTML” gomb minden szakasz forrását mutatja. A narancs keretes sávval a szakasz mozgatható, csukhatóvá tehető, elrejthető vagy közös blokkba vonható; mentés után így látja mindenki.',"
              "rvq2:'Biztosan? Kattints újra (e nézet összes mentett javítása törlődik)',"
              "sz:{fel:'Fel',le:'Le',csuk:'csukható',csukt:'A szakasz a címére kattintva nyílik és csukódik',nyit:'nyitva',nyitt:'Csukható, de alapból nyitva',rejt:'rejtve',rejtt:'A látogatók nem látják (a szerkesztőben halványan látszik)',blokk:'közös blokk neve',blokkt:'Az azonos nevű, egymást követő szakaszok egy csukható blokkba kerülnek, ez a név lesz a fejléce',bnyit:'blokk nyitva',bnyitt:'A blokk alapból nyitva'}")
EN_TIP_OLD = "tip:'Click into the sections (dashed frame). The bar formats; “HTML” shows the source of every section.'"
EN_TIP_NEW = ("tip:'Click into the sections (dashed frame). The bar formats; “HTML” shows the source of every section. The orange strip moves a section, makes it collapsible, hides it or groups it into a shared block; after saving everyone sees it so.',"
              "rvq2:'Sure? Click again (all saved edits of this view are deleted)',"
              "sz:{fel:'Up',le:'Down',csuk:'collapsible',csukt:'The section opens and closes by clicking its title',nyit:'open',nyitt:'Collapsible but open by default',rejt:'hidden',rejtt:'Visitors do not see it (faded in the editor)',blokk:'shared block name',blokkt:'Consecutive sections with the same name go into one collapsible block with this heading',bnyit:'block open',bnyitt:'The block is open by default'}")

for p in ('index.html', 'en/index.html', 'de/index.html', 'fr/index.html'):
    s = open(os.path.join(SRC, p), encoding='utf-8').read()
    for a, b, t in MAIN: s = rep(s, a, b, p + ' ' + t)
    i = s.find("const tarolok="); j = s.rfind('<script', 0, i); k = s.find('</script>', i)
    ed = s[j:k]
    for a, b, t in ED: ed = rep(ed, a, b, p + ' ' + t)
    ed = rep(ed, HU_TIP_OLD, HU_TIP_NEW, p + ' hu-szöveg')
    ed = rep(ed, EN_TIP_OLD, EN_TIP_NEW, p + ' en-szöveg')
    s = s[:j] + ed + s[k:]
    os.makedirs(os.path.dirname(os.path.join(DST, p)) or DST, exist_ok=True)
    open(os.path.join(DST, p), 'w', encoding='utf-8').write(s); print(p, 'kész', len(s))
