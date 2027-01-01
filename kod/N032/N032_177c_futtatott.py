# 177c – 1926-os állapot és változások rácscellákba (koordináta az 1933-as házból; csak biztos kapcsolat)
# n · ceg/kozt % · em (medián) · ak17 = 1917-es alapbér medián (aranykorona) · v26 = tulajdonosváltás 1926→1933 (%) · b33 = bér 1933 pengő / 1917 aranykorona (medián)
import json, collections, statistics
from pyproj import Transformer
F = Transformer.from_crs(4326, 23700, always_xy=True).transform; Bk = Transformer.from_crs(23700, 4326, always_xy=True).transform
SITE = '/home/claude/N032/work/site/data/racs/'
src = open('/home/claude/N032/work/ing38/173b_tulajdonosvaltas_idozites.py').read()
g = {}; exec(src.split("T38 = json.load")[0], g); exec("from rapidfuzz import fuzz", g); g['nevtorzs'] = g['torzs']
exec(src.split("def nevtorzs(n): return torzs(n)\n")[1].split("A = {r['haz_id']")[0], g); tv = g['tulajdonos_valt']
TIPX = {'magan': 'maganszemely', 'ceg': 'ceg', 'kozt': 'fovaros'}
D = [e for e in json.load(open('/home/claude/N032/work/ing26/ing1926_kapcs.json')) if e.get('lat')]   # N032: minden helyhez jutott tétel
A = {a['haz_id']: a for a in json.load(open('/home/claude/N032/work/ing/ing1933_geo.json'))}
BR = {b['haz1926']: b for b in json.load(open('/home/claude/N032/work/ing26/177b_berjovedelem.json'))}
for e in D:
    e['_v'] = tv({'tulajdonos_nev': e['tulajdonos_nev'], 'tulajdonos_tipus': TIPX.get(e['tulajdonos_tipus'], 'maganszemely')}, A[e['haz1933']]) if e.get('biztos33') and e.get('haz1933') in A else None
med = lambda x: (lambda y: round(statistics.median(y), 3) if y else None)([v for v in x if v is not None])
st = {}
for m in [50, 100, 200, 500]:
    C = collections.defaultdict(list)
    for e in D:
        x, y = F(e['lon'], e['lat']); C[(int(x // m), int(y // m))].append(e)
    feat = []
    for k, R in C.items():
        n = len(R)
        if n < 5: continue
        p = dict(n=n, ceg=round(100 * sum(e['tulajdonos_tipus'] == 'ceg' for e in R) / n, 1), kozt=round(100 * sum(e['tulajdonos_tipus'] == 'kozt' for e in R) / n, 1),
                 em=med([e.get('emelet') for e in R]), ak17=med([e.get('ak_aranykorona') for e in R]), m=m)
        _L = [e['_v'] for e in R if e['_v'] is not None]
        if len(_L) >= 5: p['v26'] = round(100 * sum(_L) / len(_L), 1)
        b = [BR[e['haz_id']]['arany_33_17'] for e in R if e['haz_id'] in BR]
        if len(b) >= 5: p['b33'] = med(b)
        x0, y0 = k[0] * m, k[1] * m; cs = [Bk(x0, y0), Bk(x0 + m, y0), Bk(x0 + m, y0 + m), Bk(x0, y0 + m)]
        cs = [[round(a, 6), round(c, 6)] for a, c in cs]
        feat.append({'type': 'Feature', 'id': len(feat), 'properties': dict(p, id=len(feat)), 'geometry': {'type': 'Polygon', 'coordinates': [cs + [cs[0]]]}})
    json.dump({'type': 'FeatureCollection', 'meret': m, 'features': feat}, open(SITE + f'haz26_{m}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    st[f'cella_{m}'] = len(feat)
st['terkepezett'] = len(D); _L = [e['_v'] for e in D if e['_v'] is not None]; st['valt_1926_1933'] = round(100 * sum(_L) / len(_L), 1); st['kapcsolt_1933'] = len(_L)
json.dump(st, open('/home/claude/N032/work/ing26/177c_stat.json', 'w'), ensure_ascii=False, indent=1); print(st)
