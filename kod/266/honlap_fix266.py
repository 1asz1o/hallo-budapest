# 266 – Háztulajdon: a témafejlécek pontosítása (Jelleg → Ingatlan jellege, Tulajdon → Tulajdon típusa),
# és az „arány(a)” szó törlése a százalékos mutatónevekből (a % jel egyértelművé teszi).
# Csak a háztulajdon mutatószótáraiban (HAZ_MUTATO, H42M, H26M, H31M, H38M, VALTM); a cégnézetek nevei nem változnak.
# Használat: honlap_fix266.py be.html ki.html hu|en|de|fr
import sys, re
be, ki, lang = sys.argv[1], sys.argv[2], sys.argv[3]
h = open(be, encoding='utf-8').read()

FEJ = {'hu': ("{j:'Jelleg',t:'Tulajdon',b:'Bérszint'}", "{j:'Ingatlan jellege',t:'Tulajdon típusa',b:'Bérszint'}"),
       'en': ("{j:'Character',t:'Ownership',b:'Rent level'}", "{j:'Property character',t:'Type of ownership',b:'Rent level'}"),
       'de': ("{j:'Charakter',t:'Eigentum',b:'Mietniveau'}", "{j:'Charakter der Immobilie',t:'Eigentumsart',b:'Mietniveau'}"),
       'fr': ("{j:'Caractère',t:'Propriété',b:'Niveau des loyers'}", "{j:'Caractère de l’immeuble',t:'Type de propriété',b:'Niveau des loyers'}")}[lang]
# (régi név, új név, elvárt darabszám a hat szótárban együtt)
NEVEK = {'hu': [('Cégtulajdon aránya (%)', 'Cégtulajdon (%)', 4), ('Tulajdonostársak aránya (%)', 'Tulajdonostársak (%)', 2),
                ('Családi ház és villa aránya (%)', 'Családi ház és villa (%)', 1)],
         'en': [('Share of company ownership (%)', 'Company ownership (%)', 4), ('Share of co-owners (%)', 'Co-owners (%)', 2),
                ('Share of family houses and villas (%)', 'Family houses and villas (%)', 1)],
         'de': [('Anteil des Firmeneigentums (%)', 'Firmeneigentum (%)', 4), ('Anteil der Miteigentümer (%)', 'Miteigentümer (%)', 2),
                ('Anteil der Einfamilienhäuser und Villen (%)', 'Einfamilienhäuser und Villen (%)', 1)],
         'fr': [('Part de la propriété des sociétés (%)', 'Propriété des sociétés (%)', 4), ('Part des copropriétaires (%)', 'Copropriétaires (%)', 2),
                ('Part des maisons individuelles et villas (%)', 'Maisons individuelles et villas (%)', 1)]}[lang]

def blokk(M):
    m = re.search(r'(?:const|let|var)\s+' + M + r'\s*=\s*\{', h); assert m, M
    i = m.end(); d = 1; j = i
    while d:
        c = h[j]; d += c == '{'; d -= c == '}'; j += 1
    return i, j - 1

szamlalo = {r: 0 for r, _, _ in NEVEK}
for M in ['HAZ_MUTATO', 'H42M', 'H26M', 'H31M', 'H38M', 'VALTM']:
    i, j = blokk(M); b = h[i:j]
    for regi, uj, _ in NEVEK:
        n = b.count("nev:'" + regi + "'"); szamlalo[regi] += n
        b = b.replace("nev:'" + regi + "'", "nev:'" + uj + "'")
    h = h[:i] + b + h[j:]
for regi, _, vart in NEVEK:
    assert szamlalo[regi] == vart, (regi, szamlalo[regi], vart)

regi, uj = FEJ
assert h.count('const HAZ_TEMA_FEJ=' + regi) == 1
h = h.replace('const HAZ_TEMA_FEJ=' + regi, 'const HAZ_TEMA_FEJ=' + uj)
open(ki, 'w', encoding='utf-8').write(h); print('ok', lang, szamlalo)
