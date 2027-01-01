# 250 – N033j (104) változatlan módszerrel, paraméterezett adatkönyvtárral (1929-es utcaréteg)
# N033 – a javított pontokon újrafuttatva (rögzített típusközéppontok)
# 104 – utcaszintű aggregáció az ipartopográfiában (1929): az 1929-es utcák (103 szerint összevont szakaszok)
# a rajtuk lévő szaknévsori tételek ágazati profilja szerint; típus: a legközelebbi 038-as övezettípus-profil (Hellinger-tér)
import json, collections, numpy as np
import os, sys
D = sys.argv[1] if len(sys.argv) > 1 else os.environ['W250_DATA']
E = json.load(open(D + 'elofizetok_1929.json')); AG = E['agazatok']
U = json.load(open(D + 'utcak_1929.json'))
OLD = json.load(open(D + 'cellatipusok_500m_eredeti.json'))['features']
SEC = sorted({s for f in OLD for s in f['properties']['profil']})
def hell(c):
    v = np.array([c.get(s, 0) for s in SEC], float); return np.sqrt(v / v.sum())
K = sorted({f['properties']['tipus'] for f in OLD})
CEN = np.array([np.mean([hell(f['properties']['profil']) for f in OLD if f['properties']['tipus'] == k], 0) for k in K])
C = collections.defaultdict(collections.Counter)
for t in E['tetelek']:
    if t[10] is not None and t[10] >= 0 and t[6] >= 0 and AG[t[6]] in SEC: C[t[10]][AG[t[6]]] += 1
MIN = 5; feat = []
for f in U['features']:
    c = C.get(f['properties']['id']); n = sum(c.values()) if c else 0
    if n < MIN: continue
    t = K[int(np.argmin(((CEN - hell(c)) ** 2).sum(1)))]
    p = dict(id=f['properties']['id'], nev=f['properties']['nev'], ker=f['properties'].get('ker'), mai=f['properties'].get('mai'), tipus=t, tetelek=n, profil=dict(c.most_common()))
    feat.append({'type': 'Feature', 'id': len(feat), 'properties': p, 'geometry': f['geometry']})
json.dump({'type': 'FeatureCollection', 'min_tetel': MIN, 'features': feat}, open(D + 'racs/ipar_utca.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(feat), 'utca;', dict(collections.Counter(f['properties']['tipus'] for f in feat)), '; tétel utcán:', sum(f['properties']['tetelek'] for f in feat))
