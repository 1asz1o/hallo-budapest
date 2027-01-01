# 250 – N033k (208b) változatlan módszerrel, paraméterezett adatkönyvtárral (iparv rétegek)
# N033 – a javított pontokon újrafuttatva (rögzített típusközéppontok)
# 208b – ipartopográfia: bármely két szaknévsoros év (1917, 1929, 1936, 1947, 1948, 1949) összevetése.
# Évpár-független, tömör kimenet: cellánként / utcánként és évenként az ágazati tételszámok; a böngésző a kiválasztott párra számol.
# Egységes alap MINDEN évre: a betűrendes névsorhoz kapcsolt, térképre tett szaknévsori tételek (data/elofizetok_<ev>.json) –
# 1929-ben is (20 132 tétel), hogy a párok összevethetők legyenek (az 1929-es típustérkép a teljes táblán marad, lásd 205).
# A fejléc tartalmazza az ágazatlistát, az 1929-es típusközéppontokat (Hellinger-tér) és a városi ágazati összegeket.
# Kimenet: site/data/racs/iparv_<m>.json (m = 100, 200, 500), iparv_utca.json; stat: an208/208b_stat.json
import json, collections, numpy as np
from pyproj import Transformer
import os, sys
D = sys.argv[1] if len(sys.argv) > 1 else os.environ['W250_DATA']; OUT = D + 'racs/'
EVEK = [1917, 1929, 1936, 1947, 1948, 1949]
F = Transformer.from_crs(4326, 23700, always_xy=True).transform; B = Transformer.from_crs(23700, 4326, always_xy=True).transform
def kulcs(lon, lat, m): x, y = F(lon, lat); return (int(x // m), int(y // m))
def poli(k, m):
    x0, y0 = k[0] * m, k[1] * m; cs = [B(x0, y0), B(x0 + m, y0), B(x0 + m, y0 + m), B(x0, y0 + m)]
    cs = [[round(a, 6), round(b, 6)] for a, b in cs]; return [cs + [cs[0]]]
OLD = json.load(open(D + 'cellatipusok_500m_eredeti.json'))['features']
SEC = sorted({s for f in OLD for s in f['properties']['profil']})
def hell(c): v = np.array([c.get(s, 0) for s in SEC], float); return np.sqrt(v / v.sum())
K = sorted({f['properties']['tipus'] for f in OLD})
CEN = np.array([np.mean([hell(f['properties']['profil']) for f in OLD if f['properties']['tipus'] == k], 0) for k in K])
U = json.load(open(D + 'utcak_1929.json'))['features']; UG = {f['properties']['id']: f for f in U}
P = {}; VAROS = {}
for ev in EVEK:
    E = json.load(open(D + f'elofizetok_{ev}.json')); AG = E['agazatok']
    P[ev] = [(t[0], t[1], SEC.index(AG[t[6]]), t[10]) for t in E['tetelek'] if t[0] and t[6] is not None and t[6] >= 0 and AG[t[6]] in SEC]
    VAROS[ev] = collections.Counter(a for _, _, a, _ in P[ev])
hdr = dict(evek=EVEK, agazatok=SEC, tipusok=K, kozeppont=[[round(float(x), 5) for x in r] for r in CEN],
           varos={ev: [VAROS[ev].get(i, 0) for i in range(len(SEC))] for ev in EVEK})
stat = {'tetelek': {ev: len(P[ev]) for ev in EVEK}}
def irj(nev, C, geo, extra=lambda k: {}):
    feat = []
    for k, d in C.items():
        if k is None: continue
        p = dict(extra(k)); p['c'] = {ev: {str(i): n for i, n in sorted(c.items())} for ev, c in d.items()}
        feat.append({'type': 'Feature', 'id': len(feat), 'properties': dict(p, id=len(feat)), 'geometry': geo(k)})
    json.dump(dict(hdr, type='FeatureCollection', features=feat), open(OUT + nev, 'w'), ensure_ascii=False, separators=(',', ':'))
    stat[nev] = len(feat)
for m in (100, 200, 500):
    C = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for ev in EVEK:
        for lo, la, a, _ in P[ev]: C[kulcs(lo, la, m)][ev][a] += 1
    irj(f'iparv_{m}.json', C, lambda k: {'type': 'Polygon', 'coordinates': poli(k, m)}, lambda k: {'m': m})
C = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
for ev in EVEK:
    for _, _, a, u in P[ev]:
        if u is not None and u >= 0 and u in UG: C[u][ev][a] += 1
irj('iparv_utca.json', C, lambda k: UG[k]['geometry'], lambda k: dict(sid=k, nev=UG[k]['properties']['nev'], ker=UG[k]['properties'].get('ker'), mai=UG[k]['properties'].get('mai'), m='utca'))
json.dump(stat, open(D + '../208b_stat.json', 'w'), indent=1); print(stat)
