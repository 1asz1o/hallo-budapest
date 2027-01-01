# 251 – a „Nyári és téli lakcímek” terv törlése a Tervezett fülről (a kérdés a Háztulajdon fülön ki van fejtve); négy nyelv.
# Használat: python3 honlap_fix251.py <régi oldalak könyvtára> <új oldalak könyvtára>
import os, re, shutil, sys
SRC, DST = sys.argv[1], sys.argv[2]
if os.path.exists(DST): shutil.rmtree(DST)
os.makedirs(DST)
CIM = {'index.html': 'Nyári és téli lakcímek', 'en/index.html': 'Summer and winter addresses',
       'de/index.html': 'Sommer- und Winteradressen', 'fr/index.html': 'Adresses d’été et d’hiver'}
for p, cim in CIM.items():
    s = open(os.path.join(SRC, p), encoding='utf-8').read()
    h = f'<h3 style="margin:0 0 6px">{cim}</h3>'
    assert s.count(h) == 1, (p, s.count(h))
    i = s.find(h); j = s.rfind('<div class="sect"', 0, i); k = s.find('</div>', i) + len('</div>')
    blk = s[j:k]; assert blk.count('<div') == 1 and i - j < 120, p
    m = re.match(r'\s*', s[k:]); k += m.end()
    s = s[:j] + s[k:]
    os.makedirs(os.path.dirname(os.path.join(DST, p)) or DST, exist_ok=True)
    open(os.path.join(DST, p), 'w', encoding='utf-8').write(s); print(p, 'törölve', len(blk), 'karakter')
