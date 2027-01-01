# 271b – „Még rendszerezendő elemzések” lap: a „Hogyan születnek a kapcsolatok?” és „A rétegek együtt” dobozok törlése
# (mindkét elemzés elkészült, lásd 271/1 és 271/2 jelentés). A két doboz a lap utolsó két doboza; utánuk a szerzői sor marad.
# Használat: honlap_fix271b.py be.html ki.html hu|en|de|fr
import sys
be, ki, lang = sys.argv[1], sys.argv[2], sys.argv[3]
h = open(be, encoding='utf-8').read()
C1, C2 = {'hu': ('Hogyan születnek a kapcsolatok?', 'A rétegek együtt'), 'en': ('How do ties form?', 'The layers together'),
          'de': ('Wie entstehen Verbindungen?', 'Die Schichten zusammen'), 'fr': ('Comment naissent les liens ?', 'Les couches ensemble')}[lang]
NYIT = '<div class="sect" style="margin:14px 0;padding:10px 12px;border-left:3px solid #9ECAE1"><h3 style="margin:0 0 6px">'
i = h.find('function viewTervezett(){'); j = h.find('\nfunction ', i + 10); assert i > 0 and j > i
b = h[i:j]
a1, a2 = NYIT + C1 + '</h3>', NYIT + C2 + '</h3>'
assert b.count(a1) == 1 and b.count(a2) == 1
p = b.find(a1); p2 = b.find(a2); assert p2 > p
q = b.find('<p class="muted">©', p2); assert q > p2
torolt = b[p:q]
assert torolt.count('<div') == torolt.count('</div>') == 2, (torolt.count('<div'), torolt.count('</div>'))
assert torolt.count(NYIT) == 2
b = b[:p] + b[q:]
h = h[:i] + b + h[j:]
open(ki, 'w', encoding='utf-8').write(h); print('ok', lang, len(torolt), 'karakter törölve; maradt doboz:', b.count(NYIT))
