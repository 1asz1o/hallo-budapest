# 245 – a Háztulajdon fülek „A források és összekapcsolásuk” blokkja a forrást tárgyaló első bekezdés
# (az Idősík-blokk) alá kerül, a panel végéről. A panelrendező nrmRun() függvényben (4 nyelv, azonos kód).
import sys
B = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site243/pub/'
old = """  fb.forEach(x=>{ x.open=false; fr.appendChild(x); });
  (ids.length?ids[ids.length-1]:h2).after(fr);"""
new = """  fb.forEach(x=>{ x.open=false; });
  (ids.length?ids[ids.length-1]:h2).after(...fb, fr);"""
bad = 0
for f in ['index.html', 'en/index.html', 'de/index.html', 'fr/index.html']:
    s = open(B + f, encoding='utf-8').read()
    if s.count(old) != 1:
        print('HIBA', f, s.count(old)); bad += 1; continue
    open(B + f, 'w', encoding='utf-8').write(s.replace(old, new))
print('hibák:', bad)
