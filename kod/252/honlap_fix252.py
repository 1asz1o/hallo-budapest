# 252 – a „Részletesen (minden évre érvényes)” közös legördülő megszüntetése: a szakaszok saját címükkel,
# nyitva, a korábbi helyükön állnak; hogy melyik legyen csukható és milyen fejléccel, azt a szerző dönti el. Négy nyelv.
# Használat: python3 honlap_fix252.py <régi oldalak könyvtára> <új oldalak könyvtára>
import os, shutil, sys
SRC, DST = sys.argv[1], sys.argv[2]
if os.path.exists(DST): shutil.rmtree(DST)
OLD = ("  if(G.reszl.length){ const d=document.createElement('details'); d.className='reszl'; d.open=open; const sm=document.createElement('summary');\n"
       "    sm.textContent=NRM_EGY.includes(VIEW)?NRM_T.nev.reszl1:NRM_T.nev.reszl; d.appendChild(sm); G.reszl.forEach(s=>s.n.forEach(x=>d.appendChild(x))); fr.appendChild(d); }")
NEW = "  put('reszl');   // 252: nincs közös legördülő; a szakaszok saját címükkel, nyitva (a csukhatóságról a szerző dönt)"
for p in ('index.html', 'en/index.html', 'de/index.html', 'fr/index.html'):
    s = open(os.path.join(SRC, p), encoding='utf-8').read()
    assert s.count(OLD) == 1, (p, s.count(OLD)); s = s.replace(OLD, NEW)
    os.makedirs(os.path.dirname(os.path.join(DST, p)) or DST, exist_ok=True)
    open(os.path.join(DST, p), 'w', encoding='utf-8').write(s); print(p, 'kész')
