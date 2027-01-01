# 271 – „Még rendszerezendő elemzések” lap: a „Forró pontok a térképen” doboz törlése (a forrópont-próba elkészült,
# a háztulajdon megállapításai alatt és az Ipartopográfia fülön látható). A többi doboz változatlan.
# Használat: honlap_fix271.py be.html ki.html hu|en|de|fr
import sys, re
be, ki, lang = sys.argv[1], sys.argv[2], sys.argv[3]
h = open(be, encoding='utf-8').read()
CIM = {'hu': 'Forró pontok a térképen', 'en': 'Hot spots on the map', 'de': 'Brennpunkte auf der Karte', 'fr': 'Points chauds sur la carte'}[lang]
NYIT = '<div class="sect" style="margin:14px 0;padding:10px 12px;border-left:3px solid #9ECAE1"><h3 style="margin:0 0 6px">'
i = h.find('function viewTervezett(){'); j = h.find('\nfunction ', i + 10); assert i > 0 and j > i
b = h[i:j]
a = NYIT + CIM + '</h3>'; assert b.count(a) == 1, b.count(a)
p = b.find(a); q = b.find(NYIT, p + len(a)); assert q > p   # a következő doboz eleje
torolt = b[p:q]
assert torolt.count('<div') == torolt.count('</div>'), 'a törölt rész nem zárt'
b = b[:p] + b[q:]
h = h[:i] + b + h[j:]
open(ki, 'w', encoding='utf-8').write(h); print('ok', lang, len(torolt), 'karakter törölve')
