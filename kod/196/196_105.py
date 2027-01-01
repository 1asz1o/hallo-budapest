# 105 – utcák jellegének időbeli alakulása 1906–1950: hasonló a hasonlóhoz települ-e (csomósodás), vegyessé válik-e, negyedesedik-e
# Utca = mai utcanév (a geokódolás mai_utca mezője; 1929: az utcaréteg „mai” mezője) – így az évek közt átnevezett utca is egy egység.
# Jelleg-kategóriák (8): a 7 üzleti főcsoport (076 egységes kulcsszavas besorolás) + „lakás, magánzó” (főcsoport 7 és 8 együtt).
# Mutatók utcánként és évenként (≥ 10 tétel):
#   prof  – a 8 kategória aránya; dom – domináns kategória; dom_ar – aránya
#   vegy  – vegyesség: Shannon-egyenletesség a 8 kategórián (0 = egynemű, 1 = teljesen vegyes)
#   csom  – csomósodás az utcán belül: az utca mentén egymás melletti tételpárok közül hány azonos kategóriájú,
#           a véletlen elrendezésnél vártnak a hányadosa (1 = véletlen, > 1 = „hasonló a hasonlóhoz”, < 1 = szétszórt)
#   valt  – jelleg-változás az előző feldolgozott évhez képest (Hellinger-távolság, 0–1)
# Városi szinten évenként: átlagos vegyesség, átlagos csomósodás, és a negyedesedés: a 400 m-en belüli szomszédos utcák profiljának
#   hasonlósága a véletlen (utcák közti permutáció) várakozáshoz képest (1 = véletlen, > 1 = a hasonló utcák egymás mellett vannak).
import json, collections, math, re, sys
import numpy as np
from pyproj import Transformer
from scipy.spatial import cKDTree
D = '/home/claude/work/site/data/'
K = {}; exec(open('/home/claude/w06/069_agazat_1906.py').read().split("T = json.load")[0], K); besorol = K['besorol']
MAKRO_AG = [[0, 4, 6], [2, 14, 15, 16], [1, 7, 8, 10, 12, 18], [5, 9], [3], [11, 17], [13], [19, 20], [-1]]
makro = {a: i for i, g in enumerate(MAKRO_AG) for a in g}
kat = lambda a: min(makro.get(a, 8), 7)          # 0–6 üzleti főcsoport, 7 = lakás, magánzó, besorolatlan
NK = 8
F = Transformer.from_crs(4326, 23700, always_xy=True).transform
GEO = {1945: '/home/claude/w45/tetelek_1945_geo.json', 1946: '/home/claude/w46/tetelek_1946_geo.json', 1947: '/home/claude/w47/tetelek_1947_geo.json', 1906: '/home/claude/w06/tetelek_1906_geo.json', 1917: '/home/claude/w17/tetelek_1917_geo.json', 1936: '/home/claude/w36/tetelek_1936_geo.json',
       1948: '/home/claude/w48/tetelek_1948_geo.json', 1949: '/home/claude/w49/tetelek_1949_geo.json', 1950: '/home/claude/w50/tetelek_1950_geo.json'}
EVEK = [1906, 1917, 1929, 1936, 1945, 1946, 1947, 1948, 1949, 1950]
REK = {}
for ev in EVEK:
    out = []
    if ev == 1929:
        E = json.load(open(D + 'elofizetok_1929.json')); U = {f['properties']['id']: f['properties'].get('mai') for f in json.load(open(D + 'utcak_1929.json'))['features']}
        for t in E['tetelek']:
            if t[10] is None or t[10] < 0 or not U.get(t[10]) or not t[8]: continue
            x, y = F(t[0], t[1]); out.append((U[t[10]], x, y, kat(besorol(t[3] or t[2] or '')[0])))
    else:
        for t in json.load(open(GEO[ev])):
            if t.get('szakasz', 'budapest') != 'budapest' or not t.get('lat') or not t.get('mai_utca') or t.get('geo_pontossag') != 'hazszam': continue
            x, y = F(t['lon'], t['lat']); out.append((t['mai_utca'], x, y, kat(besorol(t['teljes_nev'])[0])))
    REK[ev] = out
MIN = 10
rng = np.random.default_rng(105)
def csomosodas(P):
    """P: [(x,y,k)] egy utca tételei; sorrend az utca fő tengelye mentén (PCA), azonos helyen a sorrend véletlen"""
    X = np.array([[p[0], p[1]] for p in P]); k = np.array([p[2] for p in P])
    c = X - X.mean(0)
    if len(P) < MIN or np.allclose(c, 0): return None
    ax = np.linalg.svd(c, full_matrices=False)[2][0]; s = c @ ax
    o = np.lexsort((rng.random(len(s)), s)); kk = k[o]
    obs = np.mean(kk[1:] == kk[:-1])
    n = len(k); cnt = np.bincount(k, minlength=NK); exp = (cnt * (cnt - 1)).sum() / (n * (n - 1))
    return round(float(obs / exp), 3) if exp > 0 else None
U = collections.defaultdict(dict)    # utca → év → mutatók
PT = collections.defaultdict(list)   # utca → minden pont (geometriához)
for ev in EVEK:
    g = collections.defaultdict(list)
    for u, x, y, k in REK[ev]: g[u].append((x, y, k)); PT[u].append((x, y))
    for u, P in g.items():
        if len(P) < MIN: continue
        cnt = np.bincount([p[2] for p in P], minlength=NK); p = cnt / cnt.sum()
        H = -sum(q * math.log(q) for q in p if q > 0) / math.log(NK)
        cx, cy = np.mean([q[0] for q in P]), np.mean([q[1] for q in P])
        U[u][ev] = dict(n=len(P), prof=[round(float(q), 3) for q in p], dom=int(np.argmax(p)), dom_ar=round(float(p.max()), 3), vegy=round(H, 3), csom=csomosodas(P), csom_uz=csomosodas([q for q in P if q[2] < 7]), c=[cx, cy])
def hell(a, b): return float(np.sqrt(0.5 * ((np.sqrt(np.array(a)) - np.sqrt(np.array(b))) ** 2).sum()))
for u, d in U.items():
    ee = sorted(d)
    for a, b in zip(ee, ee[1:]): d[b]['valt'] = round(hell(d[a]['prof'], d[b]['prof']), 3); d[b]['valt_tol'] = a
# városi idősor + negyedesedés
VAROS = {}
for ev in EVEK:
    S = [(u, d[ev]) for u, d in U.items() if ev in d]
    if len(S) < 20: continue
    C = np.array([s['c'] for _, s in S]); Pm = np.array([s['prof'] for _, s in S]); T = cKDTree(C)
    pairs = T.query_pairs(400, output_type='ndarray')
    sim = lambda A, B: 1 - np.sqrt(0.5 * ((np.sqrt(A) - np.sqrt(B)) ** 2).sum(1))
    obs = sim(Pm[pairs[:, 0]], Pm[pairs[:, 1]]).mean()
    rnd = np.mean([sim(Pm[q][pairs[:, 0]], Pm[q][pairs[:, 1]]).mean() for q in (rng.permutation(len(S)) for _ in range(200))])
    cs = [s['csom'] for _, s in S if s['csom'] is not None]
    cu = [s['csom_uz'] for _, s in S if s.get('csom_uz') is not None]
    Pu = np.array([np.array(s['prof'][:7]) / max(1e-9, sum(s['prof'][:7])) for _, s in S])
    obs_u = sim(Pu[pairs[:, 0]], Pu[pairs[:, 1]]).mean(); rnd_u = np.mean([sim(Pu[q][pairs[:, 0]], Pu[q][pairs[:, 1]]).mean() for q in (rng.permutation(len(S)) for _ in range(200))])
    VAROS[ev] = dict(utca=len(S), tetel=int(sum(s['n'] for _, s in S)), vegyesseg=round(float(np.mean([s['vegy'] for _, s in S])), 3),
                     csomosodas=round(float(np.mean(cs)), 3), csomosodas_median=round(float(np.median(cs)), 3),
                     csomosodo_utca_arany=round(float(np.mean([c > 1.2 for c in cs])), 3),
                     negyedesedes=round(float(obs / rnd), 3), szomszed_hasonlosag=round(float(obs), 3), szomszedpar=int(len(pairs)),
                     lakas_arany=round(float(np.mean([s['prof'][7] for _, s in S])), 3),
                     csomosodas_uzleti=round(float(np.mean(cu)), 3) if cu else None, negyedesedes_uzleti=round(float(obs_u / rnd_u), 3))
# geometria: az 1929-es utcaréteg mai név szerint; ha nincs, a pontokból (fő tengely menti szakasz)
B = Transformer.from_crs(23700, 4326, always_xy=True).transform
GEOM = collections.defaultdict(list)
for f in json.load(open(D + 'utcak_1929.json'))['features']:
    m = f['properties'].get('mai')
    if m: GEOM[m].append(f['geometry'])
feat = []
for u, d in U.items():
    if len(d) < 2: continue                    # legalább két évben értékelhető utca
    gs = GEOM.get(u)
    if gs:
        lines = []
        for g in gs: lines += g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
        geom = {'type': 'MultiLineString', 'coordinates': lines}; gm = '1929-es utcaréteg'
    else:
        X = np.array(PT[u]); c = X - X.mean(0)
        if len(X) < 3 or np.allclose(c, 0): continue
        ax = np.linalg.svd(c, full_matrices=False)[2][0]; s = c @ ax; lo, hi = np.percentile(s, [2, 98])
        if hi - lo < 60: continue
        p0 = X.mean(0) + ax * lo; p1 = X.mean(0) + ax * hi
        geom = {'type': 'LineString', 'coordinates': [[round(v, 6) for v in B(*p0)], [round(v, 6) for v in B(*p1)]]}; gm = 'a tételek fő tengelye (becsült)'
    for e in d.values(): e.pop('c', None)
    feat.append({'type': 'Feature', 'id': len(feat), 'properties': {'utca': u, 'geom': gm, 'evek': {str(k): v for k, v in sorted(d.items())}}, 'geometry': geom})
json.dump({'type': 'FeatureCollection', 'kategoriak': ['Pénzügy, jog, irodák', 'Kereskedelem, ruházat, szolgáltatás', 'Ipar', 'Élelmiszer és vendéglátás', 'Egészségügy', 'Közlekedés, mezőgazdaság, energia', 'Oktatás, kultúra, egyház', 'Lakás, magánzó, besorolatlan'],
           'varos': VAROS, 'min_tetel': MIN, 'features': feat}, open(D + 'utca_jelleg.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(feat), 'utca'); print(json.dumps(VAROS, ensure_ascii=False, indent=0))
# a legváltozékonyabb és a legstabilabb utcák (legalább 4 évben)
L = [(u, np.mean([v['valt'] for v in d.values() if 'valt' in v]), len(d)) for u, d in U.items() if len(d) >= 4]
L.sort(key=lambda x: x[1]); print('stabil:', [(u, round(v, 2)) for u, v, _ in L[:8]]); print('változékony:', [(u, round(v, 2)) for u, v, _ in L[-8:]])
