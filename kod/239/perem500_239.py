# 239 – peremvárosok 1931: 500 m-es rács a belső 500 m-es ipartopográfiai ráccsal azonos origón és cellaméreten.
# Küszöb: legalább 30 besorolt tétel cellánként (mint a belső 500 m-es rácson); típus: legközelebbi 1929-es
# típusközéppont Hellinger-térben (a 226-os eljárás). Forró pontok csak a 200 m-es rácson vannak.
import json, collections, numpy as np
D = 'data/'
PC = json.load(open(D+'peremvarosok_1931_cimtar.json')); BUD = PC['agazatok']
I5 = json.load(open(D+'racs/ipar_500.json')); c = I5['features'][0]['geometry']['coordinates'][0]
L0, B0 = c[0]; dx = c[1][0]-c[0][0]; dy = c[2][1]-c[1][1]
ij = lambda lon, lat: (int(np.floor((lon-L0)/dx+1e-9)), int(np.floor((lat-B0)/dy+1e-9)))
cells = collections.defaultdict(list)
for t in PC['tetelek']:
    if t[0] is not None: cells[ij(t[0], t[1])].append(t)
O5 = json.load(open(D+'cellatipusok_500m.json'))['features']
DIM = [a for a in BUD if a != 'Besorolatlan']; SEC = sorted({s for f in O5 for s in f['properties']['profil']} | set(DIM))
hell = lambda p: (lambda v: np.sqrt(v/v.sum()))(np.array([p.get(s, 0) for s in SEC], float))
K = sorted({f['properties']['tipus'] for f in O5})
CEN = np.array([np.mean([hell(f['properties']['profil']) for f in O5 if f['properties']['tipus'] == k], 0) for k in K])
feats = []; fid = 950000
for k in sorted(cells):
    L = cells[k]; prof = collections.Counter(BUD[t[5]] for t in L if BUD[t[5]] != 'Besorolatlan'); n = sum(prof.values())
    if n < 30: continue
    tel = collections.Counter(t[4].split(',')[0] for t in L).most_common(1)[0][0]
    x0 = L0+k[0]*dx; y0 = B0+k[1]*dy; r6 = lambda v: round(v, 6)
    tip = int(K[int(np.argmin(((CEN-hell(dict(prof)))**2).sum(1)))])
    feats.append({'type': 'Feature', 'id': fid, 'geometry': {'type': 'Polygon', 'coordinates': [[[r6(x0), r6(y0)], [r6(x0+dx), r6(y0)], [r6(x0+dx), r6(y0+dy)], [r6(x0), r6(y0+dy)], [r6(x0), r6(y0)]]]},
                  'properties': {'tetelek': n, 'profil': dict(prof.most_common()), 'telepules': tel, 'tipus': tip}}); fid += 1
P2 = json.load(open(D+'peremvarosok_1931_200.json'))
json.dump({'type': 'FeatureCollection', 'forras': P2['forras'], 'agazatok': BUD, 'racs': 500, 'min_tetel': 30,
           'tipus_modszer': P2['tipus_modszer'], 'forro': {}, 'features': feats},
          open(D+'peremvarosok_1931_500.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(feats))  # 67
