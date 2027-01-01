# 241 – egységes panelszerkezet a jobb oldali paneleken, négy nyelven (a 240-es hibalista 3. pontja szerint).
# Nem írja át egyenként a sablonokat: a megjelenített panelt rendezi át egy nyelvfüggetlen JS-rutin
# (cím évszám nélkül, egy idősík-sor, szakaszsorrend, csukható részletek, ismétlésszűrés, bal panel és jelmagyarázat).
# A szakaszok szerepét a magyar fejlécekhez rendeljük; a többi nyelv fejléceit az állapotonkénti sorrend adja
# (fejlec_megfeleltetes.json, a 240-es mentésből).
import json, re, sys, os
S = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/fs/srv/'
HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, 'fejlec_megfeleltetes.json'), encoding='utf-8'))

CORE = {'Mit mutat a térkép?': 'mit', 'Fő megfigyelések': 'fo', 'Fő megfigyelések (jogi formás cégek)': 'fo', 'Összefoglalás': 'fo',
        'Városi összesítés': 'fo', 'Megfigyelések': 'evk', 'Statikus ábrák': 'abra', 'Korlátok': 'korl', 'Korlát': 'korl',
        'Összevethetőség és korlátok': 'korl', 'Összevethetőség': 'korl', 'Az időzítés módszere': 'korlx', 'Kapcsolódások': 'kapcs'}
EV_EXTRA = {'A vádlottak ügytípus szerint (az időszak összes vádlottja)', 'Részvénytársaságok, 1906–1909', 'Továbbélés, vezetők, házak',
            'Okiratok évente', 'Korábban már szereplő cégek új jegyzővel', 'Kik nem voltak előfizetők?',
            'Városszövet és bérszint-tördeltség', 'Lakók és tőke'}
def szerep(h):
    if h in CORE: return CORE[h]
    if re.match(r'^1[89]\d\d\s?:', h): return 'ev'
    if h in EV_EXTRA: return 'ev'
    return 'reszl'   # minden más (ipartopográfia, Bűnös város, Céghálók tanulmányrészei, ábrák, számformátumok) a csukható részbe
ROLE = {'hu': {}, 'en': {}, 'fr': {}, 'de': {}}
for h, tr in M.items():
    r = szerep(h)
    if re.match(r'^1[89]\d\d\s?:', h): continue   # évszámos technika-fejlécek: a JS mintából ismeri fel
    ROLE['hu'][h] = r
    for l in ('en', 'fr', 'de'): ROLE[l][tr[l]] = r

T = {
 'hu': dict(cim={'technika': 'Technikatörténet', 'haztulajdon': 'Háztulajdon', 'ingatlan-valtozasok': 'Ingatlantulajdon: változások',
   'ipartopografia': 'Ipartopográfia', 'valtozasok': 'Ipar: változások', 'cegek-terkep': 'Cégállomány', 'cegek-valtozasok': 'Cégek: változások',
   'cegek': 'Céghálók', 'bunos-varos': '„Bűnös” város'},
   nev={'mit': 'Mit mutat a térkép?', 'fo': 'Fő megfigyelések', 'evk': 'Ebben a korszakban', 'abra': 'Ábrák', 'korl': 'Korlátok',
   'reszl': 'Részletesen (minden évre érvényes)', 'reszl1': 'Részletesen'}, tk='Budapesti telefonkönyv (Hungaricana)',
   allapot=('<p class="muted">Állapot: terv</p>', '<p class="muted">Állapot: részben megvalósult – a villatulajdonosok kettős lakóhelye a Háztulajdon fülön (1933, „Budai második otthonok”); a telefonkönyvek nyári–téli jelzéseinek feldolgozása még hátravan.</p>')),
 'en': dict(cim={'technika': 'History of technology', 'haztulajdon': 'House ownership', 'ingatlan-valtozasok': 'Property: changes',
   'ipartopografia': 'Industrial topography', 'valtozasok': 'Industry: changes', 'cegek-terkep': 'Firm stock', 'cegek-valtozasok': 'Firms: changes',
   'cegek': 'Company networks', 'bunos-varos': '“Sinful” city'},
   nev={'mit': 'What does the map show?', 'fo': 'Main observations', 'evk': 'In this period', 'abra': 'Figures', 'korl': 'Limitations',
   'reszl': 'In detail (applies to all years)', 'reszl1': 'In detail'}, tk='Budapest telephone directory (Hungaricana)',
   allapot=('<p class="muted">Status: planned</p>', '<p class="muted">Status: partly done – the dual residences of villa owners are on the House ownership tab (1933, “Second homes in Buda”); the summer and winter marks in the telephone directories are still to be processed.</p>')),
 'fr': dict(cim={'technika': 'Histoire des techniques', 'haztulajdon': 'Propriété immobilière', 'ingatlan-valtozasok': 'Propriété : évolutions',
   'ipartopografia': 'Topographie industrielle', 'valtozasok': 'Industrie : changements', 'cegek-terkep': 'Parc d’entreprises',
   'cegek-valtozasok': 'Entreprises : évolutions', 'cegek': 'Réseaux d’entreprises', 'bunos-varos': 'Ville « coupable »'},
   nev={'mit': 'Que montre la carte ?', 'fo': 'Principales observations', 'evk': 'Au cours de cette période', 'abra': 'Figures', 'korl': 'Limites',
   'reszl': 'En détail (valable pour toutes les années)', 'reszl1': 'En détail'}, tk='Annuaire téléphonique de Budapest (Hungaricana)',
   allapot=('<p class="muted">État : en projet</p>', '<p class="muted">État : partiellement réalisé – la double résidence des propriétaires de villas figure dans l’onglet Propriété immobilière (1933, « Résidences secondaires à Buda ») ; les mentions été/hiver des annuaires restent à traiter.</p>')),
 'de': dict(cim={'technika': 'Technikgeschichte', 'haztulajdon': 'Hausbesitz', 'ingatlan-valtozasok': 'Eigentum: Veränderungen',
   'ipartopografia': 'Industrietopografie', 'valtozasok': 'Industrie: Veränderungen', 'cegek-terkep': 'Firmenbestand', 'cegek-valtozasok': 'Firmen: Veränderungen',
   'cegek': 'Firmennetzwerke', 'bunos-varos': '„Sündige“ Stadt'},
   nev={'mit': 'Was zeigt die Karte?', 'fo': 'Wichtigste Beobachtungen', 'evk': 'In diesem Zeitraum', 'abra': 'Abbildungen', 'korl': 'Grenzen',
   'reszl': 'Ausführlich (gilt für alle Jahre)', 'reszl1': 'Ausführlich'}, tk='Budapester Telefonbuch (Hungaricana)',
   allapot=('<p class="muted">Stand: geplant</p>', '<p class="muted">Stand: teilweise umgesetzt – die doppelten Wohnsitze der Villenbesitzer stehen im Reiter Hausbesitz (1933, „Zweitwohnsitze in Buda“); die Sommer- und Winter-Vermerke der Telefonbücher sind noch auszuwerten.</p>')),
}
JS = r"""
/* 241 – egységes panelszerkezet: cím évszám nélkül, egy idősík-sor, szakaszsorrend, csukható részletek, ismétlésszűrés */
const NRM_T=__T__, NRM_R=__R__, NRM_EGY=['cegek','valtozasok'];
for(const k of ['mit','fo','abra','korl']) NRM_R[NRM_T.nev[k]]=k; NRM_R[NRM_T.nev.evk]='ev';
const nrmNorm=s=>String(s||'').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
function nrmDedupe(root){
  const seen=new Set(), tw=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest('h2,h3,h4,summary,button,script,style,table.forrastab')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
  const tns=[]; while(tw.nextNode()) tns.push(tw.currentNode);
  tns.forEach(tn=>{ const parts=tn.textContent.split(/(?<=[.!?])\s+(?=[A-ZÁÉÍÓÖŐÚÜŰÀÂÇÈÉÊÎÔÙÛÄÖÜ„“«(])/u); let ch=false;
    const keep=parts.filter(p=>{ const k=nrmNorm(p); if(k.length<40) return true; if(seen.has(k)){ ch=true; return false; } seen.add(k); return true; });
    if(ch){ tn.textContent=keep.join(' '); let e=tn.parentElement; while(e&&e!==root&&!e.textContent.trim()&&!e.querySelector('img,svg,canvas,button,input,select')){ const up=e.parentElement; e.remove(); e=up; } } });
}
function nrmRun(full){
  const res=document.getElementById('res'), akt=document.getElementById('aktiv'); if(!res) return;
  const h2=res.querySelector(':scope>h2');
  if(!h2){ if(akt) akt.style.display=''; return; }
  if(!h2.dataset.n){
    const t0=[...h2.childNodes].filter(n=>!(n.classList&&n.classList.contains('evbadge'))).map(n=>n.textContent).join('');
    const ys=new Set(t0.match(/\b1[89]\d\d\b/g)||[]); if(VIEW==='technika'||VIEW==='ipartopografia') ys.add(String(EV));
    res.dataset.yrs=[...ys].join(',');
    const c=NRM_T.cim[VIEW]; h2.textContent=c||t0.replace(/[,\s]*\b1[89]\d\d\b([\s–→-]*\b1[89]\d\d\b)*/g,'').trim(); h2.dataset.n='1'; full=true;
    if(VIEW==='technika'&&!res.querySelector(':scope>.idosik')){
      const v=akt?[...akt.childNodes].filter(n=>!(n.classList&&n.classList.contains('k'))).map(n=>n.textContent).join('').trim():'';
      const d=document.createElement('div'); d.className='idosik'; d.innerHTML=(v?`<b>${esc(v)}</b> · `:'')+NRM_T.tk; h2.after(d); }
  }
  if(akt) akt.style.display='none';
  if(!full) return;
  const ys=(res.dataset.yrs||'').split(',').filter(Boolean);
  let open=false; res.querySelectorAll(':scope>details.reszl').forEach(d=>{ open=open||d.open; d.querySelector(':scope>summary')?.remove(); d.replaceWith(...d.childNodes); });
  const kids=[...res.children];
  const ids=kids.filter(x=>x.matches('.idosik')&&!x.matches('.forrasbev')), fb=kids.filter(x=>x.matches('details.forrasbev'));
  const rest=kids.filter(x=>x!==h2&&x.id!=='rminb'&&!ids.includes(x)&&!fb.includes(x));
  const intro=[], secs=[]; let cur=null;
  for(const el of rest){ if(el.tagName==='H4'){ cur={h:el,n:[el]}; secs.push(cur); } else if(cur) cur.n.push(el); else intro.push(el); }
  const G={mit:[],ev:[],fo:[],abra:[],korl:[],kapcs:[],reszl:[]};
  for(const s of secs){ const t=s.h.textContent.trim(); let r=NRM_R[t]||'ev';
    if(r==='evk'){ s.h.textContent=NRM_T.nev.evk; r='ev'; }
    else if(r==='korlx') r='korl';
    else if(NRM_T.nev[r]&&r!=='reszl') s.h.textContent=NRM_T.nev[r];
    if(/^1[89]\d\d\s?:\s*/.test(s.h.textContent)){ const u=s.h.textContent.replace(/^1[89]\d\d\s?:\s*/,''); s.h.textContent=u.charAt(0).toUpperCase()+u.slice(1); }
    G[r].push(s); }
  if(intro.length){ if(G.mit.length) G.mit[0].n.splice(1,0,...intro); else { const h=document.createElement('h4'); h.textContent=NRM_T.nev.mit; G.mit.unshift({h,n:[h,...intro]}); } }
  const fr=document.createDocumentFragment(), put=k=>G[k].forEach(s=>s.n.forEach(x=>fr.appendChild(x)));
  ['mit','ev','fo'].forEach(put);
  if(G.reszl.length){ const d=document.createElement('details'); d.className='reszl'; d.open=open; const sm=document.createElement('summary');
    sm.textContent=NRM_EGY.includes(VIEW)?NRM_T.nev.reszl1:NRM_T.nev.reszl; d.appendChild(sm); G.reszl.forEach(s=>s.n.forEach(x=>d.appendChild(x))); fr.appendChild(d); }
  ['abra','korl','kapcs'].forEach(put);
  fb.forEach(x=>{ x.open=false; fr.appendChild(x); });
  (ids.length?ids[ids.length-1]:h2).after(fr);
  if(VIEW==='cegek-terkep'||VIEW==='cegek-valtozasok') res.querySelectorAll(':scope>p.abraal').forEach(p=>ys.forEach(y=>{ const re=new RegExp(', '+y+':','g'); if(re.test(p.innerHTML)) p.innerHTML=p.innerHTML.replace(re,':'); }));
  nrmDedupe(res);
}
function nrmCtrl(){
  const c=document.getElementById('ctrl'), res=document.getElementById('res'); if(!c) return;
  c.querySelectorAll('h3').forEach(h=>{ const t=h.textContent, u=t.replace(/\s*\(\s*1[89]\d\d(\s*(→|–)\s*1[89]\d\d)?\s*\)\s*$/,''); if(u!==t) h.textContent=u; });
  if(!res||!res.querySelector(':scope>h2')) return;
  const rs=[...res.querySelectorAll('p,li')].map(e=>nrmNorm(e.textContent)).join(' | ');
  c.querySelectorAll('p').forEach(p=>{ const k=nrmNorm(p.textContent); if(k.length>=40&&rs.includes(k)){ const sc=p.closest('.sect'); p.remove();
    const h=sc&&sc.querySelector('h3'); if(h&&/^1[89]\d\d\s?:/.test(h.textContent)) h.remove(); } });
}
function nrmLeg(){
  const l=document.getElementById('mleg'), res=document.getElementById('res'); if(!l||!res||!res.dataset.yrs||!res.querySelector(':scope>h2')) return;
  const ys=res.dataset.yrs.split(',');
  l.querySelectorAll('div').forEach(d=>{ if(d.children.length) return; const t=d.textContent; let u=t;
    u=u.replace(/(^|\s*[,·]\s*)(1[89]\d\d)\s*→\s*(1[89]\d\d)(?=\s*(·|$))/g,(m,a,y1,y2)=>ys.includes(y1)&&ys.includes(y2)?'':m);
    ys.forEach(y=>{ u=u.replace(new RegExp('(^|\\s*[,·]\\s*)'+y+'(?=\\s*(·|$))','g'),''); });
    u=u.replace(/^\s*·\s*/,'').trim(); if(u!==t&&u) d.textContent=u; });
}
(function(){ let tm=null, full=false, mo=null;
  const go=()=>['res','ctrl','mleg','aktiv'].forEach(id=>{ const e=document.getElementById(id); if(e) mo.observe(e,{childList:true,subtree:true,characterData:true}); });
  const run=()=>{ mo.disconnect(); try{ nrmRun(full); nrmCtrl(); nrmLeg(); }catch(e){ console.warn('nrm',e); } full=false; go(); };
  mo=new MutationObserver(recs=>{ if(recs.some(r=>r.type==='childList'&&r.target.id==='res')) full=true; clearTimeout(tm); tm=setTimeout(run,15); });
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',go); else go(); })();
"""
CSS_OLD = '#res .idosik .k{display:block;font-size:10.5px;text-transform:uppercase;letter-spacing:.08em;opacity:.7}'
CSS_NEW = ('#res .idosik>.k{display:none}#res .idosik>b{font-weight:600}'
           '#res details.reszl{margin:14px 0 8px;border-top:1px solid rgba(128,128,128,.3);padding-top:6px}'
           '#res details.reszl>summary{cursor:pointer;font:600 13.5px Inter,sans-serif;padding:4px 0}'
           '#res details.reszl[open]>summary{margin-bottom:6px}')
ANCHOR = 'function idosikBlokk(cim,sorok){'
for lang, fn in [('hu', 'index.html'), ('en', 'en/index.html'), ('fr', 'fr/index.html'), ('de', 'de/index.html')]:
    p = S + fn; h = open(p, encoding='utf-8').read()
    assert h.count(CSS_OLD) == 1, (fn, 'css'); h = h.replace(CSS_OLD, CSS_NEW)
    i = h.find(ANCHOR); assert i > 0, fn; j = h.find('\n', i)
    t = {k: v for k, v in T[lang].items() if k in ('cim', 'nev', 'tk')}
    h = h[:j+1] + JS.replace('__T__', json.dumps(t, ensure_ascii=False)).replace('__R__', json.dumps(ROLE[lang], ensure_ascii=False)) + h[j+1:]
    a, b = T[lang]['allapot']; k = h.find('border-left:3px solid #9ECAE1"><h3'); e = h.find('</div>', k)
    assert h[k:e].count(a) == 1, (fn, 'allapot'); h = h[:k] + h[k:e].replace(a, b) + h[e:]
    assert h.count("'1929–33'") == 2, (fn, 'halozat'); h = h.replace("'1929–33'", "'1925–35'")
    open(p, 'w', encoding='utf-8').write(h); print(fn, 'kész', len(ROLE[lang]), 'fejléc')
