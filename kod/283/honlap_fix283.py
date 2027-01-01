# honlap_fix283.py – 283: az Ipartopográfia fül „Alapadatok · év” keretének látható szövege törölve (négy nyelv, hat év),
# semmi más nem változik. A keret üres, rejtett elemként marad, mert a lap programja (fkInject) a „A források és
# összekapcsolásuk” lenyíló részt az utolsó idősík-keret után illeszti be; keret nélkül a „Röviden” fölé kerülne (281-es hiba).
# Használat: python3 honlap_fix283.py <forrás lapok mappa> <cél mappa>
import sys, os, shutil
SRC, DST = sys.argv[1:3]
LAP = {'hu': 'index.html', 'en': 'en/index.html', 'de': 'de/index.html', 'fr': 'fr/index.html'}
CIMKE = {'hu': 'Alapadatok', 'en': 'Base data', 'de': 'Grunddaten', 'fr': 'Données de base'}
if os.path.exists(DST): shutil.rmtree(DST)
shutil.copytree(SRC, DST, symlinks=False)
for L, f in LAP.items():
    p = os.path.join(DST, f); t = open(p, encoding='utf-8').read()
    eleje = '<div class="idosik"><span class="k">' + CIMKE[L] + ' · ${EV}</span>'
    assert t.count(eleje) == 1, (L, t.count(eleje))
    i = t.index(eleje); j = t.index('</div>', i)
    torolt = t[i + len(eleje):j]
    uj = '<div class="idosik" hidden><span class="k">' + CIMKE[L] + ' · ${EV}</span>'
    t = t[:i] + uj + t[j:]
    open(p, 'w', encoding='utf-8').write(t)
    print(L, 'törölt szöveg', len(torolt), 'karakter:', torolt[:90].replace('\n', ' '), '…')
