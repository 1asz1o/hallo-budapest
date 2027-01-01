# 267 – Változások fül, bal oldali lista: a Tulajdonosváltás 1933 → 1942 külön egység (saját fejléc),
# alatta a többi 1933–1942-es változásmutató „Egyéb változások” címen.
# Használat: honlap_fix267.py be.html ki.html hu|en|de|fr
import sys, re
be, ki, lang = sys.argv[1], sys.argv[2], sys.argv[3]
h = open(be, encoding='utf-8').read()
REGI = {'hu': 'Változás 1933 → 1942', 'en': 'Change 1933 → 1942', 'de': 'Veränderung 1933 → 1942', 'fr': 'Évolution 1933 → 1942'}[lang]
VALT, EGYEB = {'hu': ('Tulajdonosváltás 1933 → 1942', 'Egyéb változások'),
               'en': ('Change of owner 1933 → 1942', 'Other changes'),
               'de': ('Eigentümerwechsel 1933 → 1942', 'Weitere Veränderungen'),
               'fr': ('Changement de propriétaire 1933 → 1942', 'Autres évolutions')}[lang]

# a VALTM első kulcsa a tulajdonosváltás (valt)
m = re.search(r"const VALTM\s*=\s*\{\s*valt\s*:", h); assert m, 'VALTM.valt'

regi = "<h3>" + REGI + "</h3>${Object.entries(VALTM).map(_r).join('')}"
uj = ("<h3>" + VALT + "</h3>${_r(['valt',VALTM.valt])}<h3>" + EGYEB +
      "</h3>${Object.entries(VALTM).filter(([k])=>k!=='valt').map(_r).join('')}")
assert h.count(regi) == 1, h.count(regi)
h = h.replace(regi, uj)
# a fejlécek egységként, térközzel váljanak el az előző mutatótól (csak ezen a listán)
i = h.find(uj); j = h.rfind('<div class="sect">', 0, i); assert 0 < j and i - j < 600
h = h[:j] + '<div class="sect valtlista">' + h[j + len('<div class="sect">'):]
regi_css = 'body.light .sect h3{color:var(--paper-muted)}'
assert h.count(regi_css) == 1
h = h.replace(regi_css, regi_css + '\n.valtlista label.chk + h3{margin-top:14px}')
open(ki, 'w', encoding='utf-8').write(h); print('ok', lang)
