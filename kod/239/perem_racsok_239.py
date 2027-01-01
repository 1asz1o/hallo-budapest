# 239 – peremvárosok 1931: 50, 100 és 500 m-es rács a belső ipartopográfiai rácsokkal azonos rácsvonalakon.
# Küszöb a belső rácsokéval azonos (50/100/200 m: ≥10, 500 m: ≥30 besorolt tétel); típus: legközelebbi 1929-es
# típusközéppont Hellinger-térben (a 226-os eljárás). A 200 m-es rács (forró pontokkal) a 226-os fájl marad.
import json, collections, numpy as np, sys
D = sys.argv[1] if len(sys.argv) > 1 else 'data/'
PC = json.load(open(D+'peremvarosok_1931_cimtar.json')); BUD = PC['agazatok']
def racs(r):
    I = json.load(open(D+f'racs/ipar_{r}.json')); X = []; Y = []
    for f in I['features']:
        c = f['geometry']['coordinates'][0]; X.append(c[0][0]); Y.append(c[0][1])
    c = I['features'][0]['geometry']['coordinates'][0]; dx0 = c[1][0]-c[0][0]; dy0 = c[2][1]-c[1][1]
    X = np.array(X); Y = np.array(Y); L0 = X.min(); B0 = Y.min()
    dx = (X.max()-L0)/round((X.max()-L0)/dx0); dy = (Y.max()-B0)/round((Y.max()-B0)/dy0)
    return L0, B0, dx, dy, I.get('min_tetel', 10)
O5 = json.load(open(D+'cellatipusok_500m.json'))['features']
SEC = sorted({s for f in O5 for s in f['properties']['profil']} | {a for a in BUD if a != 'Besorolatlan'})
hell = lambda p: (lambda v: np.sqrt(v/v.sum()))(np.array([p.get(s, 0) for s in SEC], float))
K = sorted({f['properties']['tipus'] for f in O5})
CEN = np.array([np.mean([hell(f['properties']['profil']) for f in O5 if f['properties']['tipus'] == k], 0) for k in K])
P2 = json.load(open(D+'peremvarosok_1931_200.json')); OUT = {}
for r, fid in [(50, 930000), (100, 940000), (500, 950000)]:
    L0, B0, dx, dy, mt = racs(r)
    cells = collections.defaultdict(list)
    for t in PC['tetelek']:
        if t[0] is not None: cells[(int(np.floor((t[0]-L0)/dx+1e-9)), int(np.floor((t[1]-B0)/dy+1e-9)))].append(t)
    feats = []
    for k in sorted(cells):
        L = cells[k]; prof = collections.Counter(BUD[t[5]] for t in L if BUD[t[5]] != 'Besorolatlan'); n = sum(prof.values())
        if n < mt: continue
        tel = collections.Counter(t[4].split(',')[0] for t in L).most_common(1)[0][0]
        x0 = L0+k[0]*dx; y0 = B0+k[1]*dy; r6 = lambda v: round(v, 6)
        tip = int(K[int(np.argmin(((CEN-hell(dict(prof)))**2).sum(1)))])
        feats.append({'type': 'Feature', 'id': fid, 'geometry': {'type': 'Polygon', 'coordinates': [[[r6(x0), r6(y0)], [r6(x0+dx), r6(y0)], [r6(x0+dx), r6(y0+dy)], [r6(x0), r6(y0+dy)], [r6(x0), r6(y0)]]]},
                      'properties': {'tetelek': n, 'profil': dict(prof.most_common()), 'telepules': tel, 'tipus': tip}}); fid += 1
    OUT[str(r)] = {'type': 'FeatureCollection', 'forras': P2['forras'], 'agazatok': BUD, 'racs': r, 'min_tetel': mt,
                   'tipus_modszer': P2['tipus_modszer'], 'forro': {}, 'features': feats}
    print(r, 'm:', len(feats), 'cella, küszöb', mt, dict(collections.Counter(f['properties']['telepules'] for f in feats)))
# egy fájlban, hogy a honlap fájlszáma ne nőjön (a 200 m-es rács a 226-os fájl marad)
json.dump(OUT, open(D+'peremvarosok_1931_racsok.json', 'w'), ensure_ascii=False, separators=(',', ':'))
