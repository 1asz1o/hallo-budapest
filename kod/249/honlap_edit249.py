# 249 – forrásleírások a fülek „A források és összekapcsolásuk” blokkjában: kötetenként lapkivágat + paraméterek.
# Futtatás: python3 honlap_edit249.py <pub_mappa> <kivágat_mappa>
import sys, json, base64, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forrasleiras_adatok import build, LAB, KEPES

PUB = sys.argv[1].rstrip('/') + '/'
KIV = sys.argv[2].rstrip('/') + '/'

# 1) a kivágatok egy közös, igény szerint betöltött JSON-fájlban (512-es fájlkorlát)
img = {}
for k in sorted(KEPES):
    f = KIV + k + '.jpg'
    img[k] = base64.b64encode(open(f, 'rb').read()).decode()
os.makedirs(PUB + 'data', exist_ok=True)
json.dump(img, open(PUB + 'data/forras_kivagatok.json', 'w'), separators=(',', ':'))
print('kivágatok:', len(img), 'db,', os.path.getsize(PUB + 'data/forras_kivagatok.json') // 1024, 'KB')

CSS = ('.fkb .fkt,.fkw .fkt{margin:.3em 0;border-top:1px solid rgba(128,128,128,.25);padding-top:.3em}.fkt>summary{cursor:pointer;font-weight:600}'
       '.fkw>summary{cursor:pointer;font-weight:600;margin:.7em 0 .2em}.fktab th{width:8.6em;font-weight:600;white-space:normal}.fkimg{margin:.3em 0}.fkimg img{margin:4px 0}')

JS = r"""
/* ---------- 249: forrásleírások (kötetenként lapkivágat + paraméterek) ---------- */
const FKOT=__FKOT__, FKL=__FKL__; let FKIMG=null;
function fkKeys(){
  const T=y=>+y===1945?['t1945','p1945']:+y===1946?['p1946','t1945','p1945']:['t'+y], SZ=new Set(['1917','1929','1936','1947','1948','1949']), TS=y=>[...T(y),...(SZ.has(String(y))?['s'+y]:[])];
  switch(VIEW){
    case 'varos': case 'technika': return T(EV);
    case 'ipartopografia': return [...T(EV),'s'+EV];
    case 'haztulajdon': { const a=['1926','1931','1933','1938','1942']; return [HAZEV,...a.filter(x=>x!==HAZEV)].map(x=>'i'+x); }
    case 'ingatlan-valtozasok': return h42m==='v26'?['i1926','i1933']:h42m==='v31'?['i1931','i1933']:h42m==='i38'?['i1938','i1933','i1942']:['i1933','i1942'];
    case 'valtozasok': return VCFORR==='sz'?IVPAR.map(y=>'s'+y):(VCPAR||[1906,1950]).flatMap(T);
    case 'cegek-terkep': return CEGEV==='1921'?['cm1921']:CEGEV==='1941'?['c1941']:TS(CEGEV);
    case 'cegek-valtozasok': return CEGPAR==='1920–44'?['bk']:[...new Set(CEGPAR.split('→').flatMap(TS))];
    case 'cegek': return ['bk','t1929','i1933'];
    case 'bunos-varos': return ['bb'];
  } return null; }
function fkItem(k){ const f=FKOT[k]; if(!f) return '';
  return `<details class="fkt" data-k="${f.k||''}"><summary>${esc(f.t)}</summary>${f.k?`<div class="fkimg"><span class="muted">${FKL.betolt}</span></div>${f.ka?`<p class="abraal">${FKL.kep}: ${esc(f.ka)}</p>`:''}`:''}<table class="forrastab fktab">${f.p.map(([a,b])=>`<tr><th>${esc(a)}</th><td>${esc(b)}</td></tr>`).join('')}</table></details>`; }
function fkInject(){
  const res=document.getElementById('res'); if(!res) return;
  let ks=null; try{ ks=fkKeys(); }catch(e){ ks=null; }
  const w=res.querySelector('.fkw'), sig=(ks||[]).filter(k=>FKOT[k]).join(',');
  if(w&&w.dataset.fk===sig) return;
  if(w){ const p=w.closest('details.fkb'); (p||w).remove(); }
  if(!sig) return;
  const items=sig.split(',').map(fkItem).join('');
  const hb=res.querySelector(':scope>details.forrasbev:not(.fkb)');
  if(hb){ hb.insertAdjacentHTML('beforeend',`<details class="fkw" data-fk="${sig}"><summary>${FKL.sub}</summary><p class="muted">${FKL.intro}</p>${items}</details>`); return; }
  const blk=`<details class="idosik forrasbev fkb"><summary><b>${FKL.head}</b></summary><div class="fkw" data-fk="${sig}"><p class="muted">${FKL.intro}</p>${items}</div></details>`;
  const anc=[...res.querySelectorAll(':scope>.idosik:not(.forrasbev)')].pop()||res.querySelector(':scope>h2');
  if(anc) anc.insertAdjacentHTML('afterend',blk); else res.insertAdjacentHTML('afterbegin',blk);
}
document.addEventListener('toggle',async e=>{ const d=e.target; if(!(d instanceof HTMLElement)||!d.matches('details.fkt')||!d.open) return;
  const k=d.dataset.k, box=d.querySelector('.fkimg'); if(!k||!box||box.dataset.ok) return;
  try{ if(!FKIMG) FKIMG=await fetch(DROOT+'data/forras_kivagatok.json').then(r=>r.json()); const b=FKIMG[k]; if(!b){ box.remove(); return; }
    box.innerHTML=`<img alt="${esc(FKOT[Object.keys(FKOT).find(x=>FKOT[x].k===k)]?.t||'')}" src="data:image/jpeg;base64,${b}">`; box.dataset.ok='1';
    box.querySelector('img').addEventListener('click',ev=>hbZoom(ev.target.src)); }catch(err){ box.textContent=''; } },true);
"""

def edit(path, lang):
    s = open(path, encoding='utf-8').read(); n0 = len(s)
    fk = build(lang)
    fkl = {k: LAB[lang][k] for k in ('head', 'sub', 'intro', 'kep', 'betolt')}
    js = JS.replace('__FKOT__', json.dumps(fk, ensure_ascii=False, separators=(',', ':'))).replace('__FKL__', json.dumps(fkl, ensure_ascii=False))
    a = 'let CEGA=null;'; assert s.count(a) == 1; s = s.replace(a, js.strip() + '\n' + a)
    a = 'nrmRun(full); nrmCtrl(); nrmLeg();'; assert s.count(a) == 1; s = s.replace(a, 'nrmRun(full); try{ fkInject(); }catch(e){ console.warn(\'fk\',e); } nrmCtrl(); nrmLeg();')
    a = '.idosik{'; i = s.find(a); assert i > 0; k = s.find('}', i) + 1; s = s[:k] + CSS + s[k:]
    # a szerkesztő ne tekintse szerkeszthető szakasznak a generált forrásleírást
    a = "[c,...c.querySelectorAll(':scope>details')].forEach(par=>{"; assert s.count(a) == 1
    s = s.replace(a, "[c,...c.querySelectorAll(':scope>details:not(.fkb)')].forEach(par=>{")
    open(path, 'w', encoding='utf-8').write(s); print(path, n0, '->', len(s))

for p, l in [('index.html', 'hu'), ('en/index.html', 'en'), ('de/index.html', 'de'), ('fr/index.html', 'fr')]:
    edit(PUB + p, l)
