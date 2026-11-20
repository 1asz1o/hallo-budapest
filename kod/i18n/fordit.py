# lefordított index.html előállítása: python3 fordit.py <nyelv>  →  /home/claude/work/site/<nyelv>/index.html
import re, json, sys, importlib, os
LANG = sys.argv[1]
SRC = '/home/claude/work/site/index.html'
M = json.load(open(f'/home/claude/work/i18n/{LANG}.json'))   # magyar szakasz → fordítás (kulcs szerinti, sorrendfüggetlen)
M = {k: v.replace("'", "’").replace('"', '”') for k, v in M.items()}   # a JS-sztringhatárolók épségéért
_k = open('/home/claude/work/i18n/kinyer.py').read().split("# a <style> blokkokat kihagyjuk")[0]
exec(re.sub(r"SRC = .*\ns = open\(SRC.*\n", "", _k))
SRC = '/home/claude/work/site/index.html'
s = open(SRC, encoding='utf-8').read()
skip = [(m.start(), m.end()) for m in re.finditer(r'<style[\s\S]*?</style>', s)]
cm = [(m.start(), m.end()) for m in re.finditer(r'/\*[\s\S]*?\*/|(?<![:\w])//[^\n]*', s)]
out = []; pos = 0; n = 0; maradt = set()
for m in RUN.finditer(s):
    if any(a <= m.start() < b for a, b in skip + cm): continue
    bal = s[max(0, m.start() - 4):m.start()]; jobb = s[m.end():m.end() + 4]
    if re.search(r'[=!]==?\s*.$', bal) or re.match(r'.\s*[=!]==?', jobb): continue
    t = m.group(0).strip()
    if t in M and re.fullmatch(r'[A-Za-z]+', t) and not (s[m.start()-1:m.start()] == '>' and s[m.end():m.end()+1] == '<'):
        continue   # ékezet nélküli egyszavas érték csak HTML-szövegként (>…<) fordítható, kódértékként (pl. 'utca' mód) nem
    if t in M:
        a = m.start() + m.group(0).index(t)
        out.append(s[pos:a]); out.append(M[t]); pos = a + len(t); n += 1
    elif jelolt(t): maradt.add(t)
out.append(s[pos:]); r = ''.join(out)
# relatív hivatkozások a nyelvi almappából
r = re.sub(r'''(["'(`])(data/|img/|docs/|vendor/)''', r'\1../\2', r)
r = r.replace('<html lang="hu"', f'<html lang="{LANG}"')
import importlib as _il
_HU = json.load(open('/home/claude/work/site/data/elofizetok_1929.json'))['agazatok']
_A = dict(zip(_HU, _il.import_module('agt').AGT[LANG]))
r = r.replace('const AGT={};', 'const AGT=' + json.dumps(_A, ensure_ascii=False) + ';', 1)
r = r.replace('data-nyelvalap=""', 'data-nyelvalap="../"').replace(f'data-l="{LANG}" class="', f'data-l="{LANG}" class="on ').replace('data-l="hu" class="on ', 'data-l="hu" class="')
os.makedirs(f'/home/claude/work/site/{LANG}', exist_ok=True)
open(f'/home/claude/work/site/{LANG}/index.html', 'w', encoding='utf-8').write(r)
json.dump(sorted(maradt), open(f'/home/claude/work/i18n/maradt_{LANG}.json', 'w'), ensure_ascii=False, indent=0)
print(LANG, 'csere:', n, '· fordítatlan szakasz:', len(maradt))
