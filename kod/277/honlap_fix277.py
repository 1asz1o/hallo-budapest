# honlap_fix277.py – 277: a „rangvesztés”, „csúszás”, „gazdacsere” típusú rövidítések helyett pontos szöveg; a K257 két ábrája újrarajzolva
# Használat: python3 honlap_fix277.py <forrás lapok mappa> <cél mappa> <ábrák mappa> <panelszoveg db-másolat (jsonl)> <új db doc json>
import sys, os, re, json, base64, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k277_szovegek import K257, EGYEB

SRC, DST, ABR, DBIN, DBOUT = sys.argv[1:6]
LANGS = {'hu': 'index.html', 'en': 'en/index.html', 'de': 'de/index.html', 'fr': 'fr/index.html'}
CSAK_UJ = {('hu', 0): False}   # tájékoztató

def edH(s):  # a lap edH() függvényének (260) pontos mása: 32 bites előjeles egész aritmetika
    a, b = 5381, 52711
    def i32(x): x &= 0xFFFFFFFF; return x - (1 << 32) if x >= (1 << 31) else x
    for ch in s:
        c = ord(ch)
        a = i32((a << 5) + a + c)
        b = i32(((b << 5) + b) ^ c)
    def b36(n):
        n &= 0xFFFFFFFF; d = '0123456789abcdefghijklmnopqrstuvwxyz'; o = ''
        while True:
            n, r = divmod(n, 36); o = d[r] + o
            if n == 0: return o
    return b36(a) + b36(b) + b36(len(s))

if os.path.exists(DST): shutil.rmtree(DST)
shutil.copytree(SRC, DST, symlinks=False)
naplo = []
tok = {}
for lang, f in LANGS.items():
    p = os.path.join(DST, f); t = open(p, encoding='utf-8').read()
    i = t.find('const K257='); e = t.find('\n', i); seg = t[i:e]
    for n, (old, new) in enumerate(K257[lang]):
        c = seg.count(old)
        naplo.append((lang, 'K257', old[:70], c))
        if c: seg = seg.replace(old, new)
        elif not (lang == 'hu' and ('csúsztak le' in old or 'sem 1938 előtt, sem utána.</li>' in old)):
            raise SystemExit(f'HIÁNYZIK {lang}: {old[:90]}')
    uris = re.findall(r'data:image/png;base64,[A-Za-z0-9+/=]+', seg)
    assert len(uris) == 2, (lang, len(uris))
    for k, u in enumerate(uris):
        b = open(os.path.join(ABR, f'k257_abra{k+1}_{lang}.png'), 'rb').read()
        nu = 'data:image/png;base64,' + base64.b64encode(b).decode()
        seg = seg.replace(u, nu)
        if lang == 'hu': tok[edH(u)] = edH(nu)
    t = t[:i] + seg + t[e:]
    for old, new in EGYEB[lang]:
        c = t.count(old); naplo.append((lang, 'egyéb', old[:70], c))
        if not c: raise SystemExit(f'HIÁNYZIK {lang}: {old[:90]}')
        t = t.replace(old, new)
    open(p, 'w', encoding='utf-8').write(t)

# a mentett magyar szövegjavítás (panelszoveg/hu__ingatlan-valtozasok): o és uj ugyanazokkal a cserékkel, az ábrajelek az új ábrákra
rows = []
for line in open(DBIN, encoding='utf-8'):
    line = line.strip()
    if line and '{' in line: rows.append(json.loads(line[line.find('{'):]))
doc = next(r for r in rows if r['id'] == 'hu__ingatlan-valtozasok')
d = doc['data']; r = d['s'][0]
assert r['k'] == 'Házak a bérjövedelem-rangsorban 1933 és 1942 között'
for fld in ('o', 'uj'):
    s = r[fld]
    for old, new in K257['hu']:
        c = s.count(old); naplo.append(('db', fld, old[:70], c)); s = s.replace(old, new)
    for regi, uj in tok.items():
        c = s.count('data:,edimg-' + regi); naplo.append(('db', fld, 'ábrajel ' + regi, c)); s = s.replace('data:,edimg-' + regi, 'data:,edimg-' + uj)
    r[fld] = s
for need in ('rangvesztés', 'csúszás', 'csúsztak', 'rangváltozás'):
    assert need not in r['o'] and need not in r['uj'], need
json.dump({'version': doc['version'], 'data': d}, open(DBOUT, 'w', encoding='utf-8'), ensure_ascii=False)
for x in naplo: print(*x, sep=' | ')
print('ábrajelek:', tok)
