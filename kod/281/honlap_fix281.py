# honlap_fix281.py – 281: az Ipartopográfia fül felső „Alapadatok · év” kerete törölve (négy nyelv, mind a hat év).
# A keretből csak a letöltési sor marad meg, a honlap többi fülének mintájára külön halvány bekezdésként
# a „Kattints egy cellára…” bekezdés után. A többi mondata máshol is megvan (adatlépcső-táblázat, évgombok,
# kattintási tipp, Feldolgozott források menüpont).
# Használat: python3 honlap_fix281.py <forrás lapok mappa> <cél mappa>
import sys, os, shutil
SRC, DST = sys.argv[1:3]
LAP = {'hu': 'index.html', 'en': 'en/index.html', 'de': 'de/index.html', 'fr': 'fr/index.html'}
# (a keret eleje, a letöltési sor eleje, a keret utáni kattintási bekezdés eleje, a letöltés szava)
JEL = {'hu': ('<div class="idosik"><span class="k">Alapadatok · ${EV}</span>', '<br>Letöltés: ', '<p class="muted">Kattints egy cellára', '. Egy cellára vagy utcára kattintva'),
       'en': ('<div class="idosik"><span class="k">Base data · ${EV}</span>', '<br>Download: ', '<p class="muted">Click a cell or', '. Clicking a cell or street'),
       'de': ('<div class="idosik"><span class="k">Grunddaten · ${EV}</span>', '<br>Download: ', '<p class="muted">Klicke auf eine Zelle', '. Ein Klick auf eine Zelle'),
       'fr': ('<div class="idosik"><span class="k">Données de base · ${EV}</span>', '<br>Téléchargement : ', '<p class="muted">Clique sur une cellule', '. Un clic sur une cellule')}
if os.path.exists(DST): shutil.rmtree(DST)
shutil.copytree(SRC, DST, symlinks=False)
for L, f in LAP.items():
    p = os.path.join(DST, f); t = open(p, encoding='utf-8').read()
    eleje, let, katt, vege = JEL[L]
    assert t.count(eleje) == 1, (L, 'keret', t.count(eleje))
    i = t.index(eleje); j = t.index('</div>', i) + len('</div>')
    keret = t[i:j]
    a = keret.index(let) + len('<br>'); b = keret.index(vege)
    letoltes = '<p class="muted">' + keret[a:b] + '.</p>'
    t = t[:i] + t[j:]
    k = t.index(katt, i); k2 = t.index('</p>', k) + len('</p>')
    assert k - i < 200, (L, 'a kattintási bekezdés nem közvetlenül a keret után áll')
    t = t[:k2] + '\n   ' + letoltes + t[k2:]
    open(p, 'w', encoding='utf-8').write(t)
    print(L, 'törölve', len(keret), 'karakter; új sor:', letoltes[:160])
