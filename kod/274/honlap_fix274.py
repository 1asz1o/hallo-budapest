# 274 – A „Még rendszerezendő elemzések” menüpont megszüntetése (4 nyelv).
# Az utolsó tervdoboz a 273-ban lekerült, a lap üres maradt. Törölve: a menülink, a 'tervezett' nézet az engedélyezett nézetek
# listájából és a nézetválasztóból, valamint a viewTervezett függvény. Egy régi #tervezett link vagy a böngészőben tárolt
# 'tervezett' nézet így a nézetválasztó alapértelmezésére (Térkép és kereső) esik vissza.
# Használat: honlap_fix274.py be.html ki.html
import sys, re
be, ki = sys.argv[1], sys.argv[2]
h = open(be, encoding='utf-8').read()
n0 = len(h)
# 1) menülink (a sorral együtt)
m = re.findall(r'\n[ \t]*<a href="#tervezett" data-v="tervezett">.*?</a>', h, flags=re.S)
assert len(m) == 1 and m[0].count('</a>') == 1, len(m)
h = h.replace(m[0], '')
# 2) engedélyezett nézetek listája
a = "'bunos-varos','tervezett'].includes(v)"; assert h.count(a) == 1
h = h.replace(a, "'bunos-varos'].includes(v)")
# 3) nézetválasztó
a = ",tervezett:viewTervezett"; assert h.count(a) == 1
h = h.replace(a, "")
# 4) a viewTervezett függvény
i = h.find('function viewTervezett(){'); j = h.find('\nfunction ', i + 10); assert i > 0 and j > i
f = h[i:j]; assert re.sub(r'\s+', '', f).endswith('`;}') and f.count('function ') == 1, f[-80:]
h = h[:i] + h[j + 1:]
assert 'tervezett' not in re.sub(r'tervezett metszet', '', h), [h[x.start()-60:x.start()+40] for x in re.finditer('tervezett', h)][:3]
assert 'viewTervezett' not in h and 'data-v="tervezett"' not in h
open(ki, 'w', encoding='utf-8').write(h)
print('ok', be, '|', n0 - len(h), 'karakterrel rövidebb')
