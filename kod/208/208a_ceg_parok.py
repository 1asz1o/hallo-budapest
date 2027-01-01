# 208a – cégek: bármely két év összevetése. A 194b kapcsolási szabályával (hívószám + név, a TELJES betűrendes névsorhoz)
# mind a 66 évpárra (12 év) kiszámoljuk, mely A-évi cégek találhatók meg a B-évi névsorban; a cellánkénti adatokat évpár-független,
# tömör formában írjuk ki, a böngésző a kiválasztott párra számolja a 194c-vel azonos mutatókat (dlq, mg, na, nb).
# 1921 (Cégmutató): nincs előfizetői alap (dlq nem számolható); B-évként a cégmutató saját névsora a „teljes névsor”.
# Kimenet: site/data/racs/cegp_<m>.json (m = 50, 100, 200, 500); an208/208a_parok.json (városi összesítés párankénti), stat.
import json, collections, itertools, sys, time
W = '/home/claude/work/'
src = open(W + 'ceg/194b_kapcsolas_teljes.py').read()
src = src.split('PAROK = [')[0]
g = {'__name__': '__208__'}; exec(compile(src, '194b', 'exec'), g)
R, TELJ, keres, index, szavak, tav, SZAM6 = g['R'], g['TELJ'], g['keres'], g['index'], g['szavak'], g['tav'], g['SZAM6']
TELJ[1921] = [dict(w=szavak(r['nev']), d='', lat=r['lat'], lon=r['lon']) for r in R[1921]]
EVEK = sorted(R)
OSSZ = {int(k): v for k, v in json.load(open(W + 'ceg/osszes_elofizeto.json')).items()}
# 1) kapcsolás minden párra
REGI = json.load(open(W + 'ceg/valtozas.json'))
TAL = {}; t0 = time.time(); IXc = {}
for a, b in itertools.combinations(EVEK, 2):
    szam = a in SZAM6 and b in SZAM6
    if b not in IXc: IXc[b] = index(TELJ[b])
    TAL[(a, b)] = {r['i'] for r in R[a] if keres(r, TELJ[b], IXc[b], szam) is not None}
    k = f'{a}_{b}'
    if k in REGI:
        old = {int(i) for i, v in REGI[k]['ki'].items() if v != 'eltunt'}
        assert old == TAL[(a, b)], (k, len(old ^ TAL[(a, b)]))
print('kapcsolás kész', round(time.time() - t0), 's; a 9 korábbi pár egyezik')
# 2) városi cégarány évenként és cégkörönként (194c)
VAROS = {}
for ev in EVEK:
    tot = sum(1 for lo, la in OSSZ.get(ev, []) if lo is not None)
    for kor, fl in (('j', 'jogi'), ('s', 'szak')):
        nf = sum(1 for r in R[ev] if r[fl] and r['lat'] is not None)
        VAROS[f'{ev}{kor}'] = nf / tot if tot and nf else None
# 3) cellák
from pyproj import Transformer
F = Transformer.from_crs(4326, 23700, always_xy=True).transform; Bk = Transformer.from_crs(23700, 4326, always_xy=True).transform
def cella(lon, lat, m): x, y = F(lon, lat); return (int(x // m), int(y // m))
def geom(k, m):
    x0, y0 = k[0] * m, k[1] * m; cs = [[round(a, 6), round(b, 6)] for a, b in (Bk(x0, y0), Bk(x0 + m, y0), Bk(x0 + m, y0 + m), Bk(x0, y0 + m))]
    return {'type': 'Polygon', 'coordinates': [cs + [cs[0]]]}
stat = {}
for m in (50, 100, 200, 500):
    ALL = {ev: collections.Counter(cella(lo, la, m) for lo, la in OSSZ[ev] if lo is not None) for ev in OSSZ}
    C = collections.defaultdict(lambda: collections.defaultdict(lambda: {'j': [], 's': []}))
    for ev in EVEK:
        for r in R[ev]:
            if r['lat'] is None: continue
            k = cella(r['lon'], r['lat'], m)
            if r['jogi']: C[k][ev]['j'].append(r)
            if r['szak']: C[k][ev]['s'].append(r)
    feat = []
    for k, D in C.items():
        p = {'t': {}, 'j': {}, 's': {}, 'g': {}}
        for ev in OSSZ:
            if ALL[ev].get(k): p['t'][ev] = ALL[ev][k]
        for ev, d in D.items():
            for kor in 'js':
                if d[kor]: p[kor][ev] = len(d[kor])
        for a, b in itertools.combinations(EVEK, 2):
            v = []
            for kor in 'js':
                L = D[a][kor] if a in D else []
                v.append(sum(r['i'] in TAL[(a, b)] for r in L) if len(L) >= 5 else -1)
            if v != [-1, -1]: p['g'][f'{a}_{b}'] = v
        for x in ('t', 'j', 's', 'g'):
            if not p[x]: del p[x]
        feat.append({'type': 'Feature', 'id': len(feat), 'properties': p, 'geometry': geom(k, m)})
    json.dump({'type': 'FeatureCollection', 'meret': m, 'evek': EVEK, 'varos': VAROS, 'features': feat},
              open(W + f'site/data/racs/cegp_{m}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    stat[m] = len(feat)
# 4) városi összesítés párankénti (újra megtalált arány, cégkörönként)
OSZ = {}
for a, b in itertools.combinations(EVEK, 2):
    o = {}
    for kor, fl in (('j', 'jogi'), ('s', 'szak')):
        A = [r for r in R[a] if r[fl]]
        if A: o[kor] = [len(A), sum(r['i'] in TAL[(a, b)] for r in A)]
    OSZ[f'{a}_{b}'] = o
json.dump(OSZ, open(W + 'an208/208a_parok.json', 'w'), ensure_ascii=False)
json.dump(dict(cellak=stat, parok=len(OSZ)), open(W + 'an208/208a_stat.json', 'w'), indent=1)
print(stat)
