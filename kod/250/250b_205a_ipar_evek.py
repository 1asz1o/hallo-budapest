# 250 – N033i (205a) változatlan módszerrel, paraméterezett adatkönyvtárral (a rácsok, utcák, DBSCAN és a közös tengelyek újraépítése)
# N033 – a javított pontokon újrafuttatva (rögzített típusközéppontok)
# 205a – ipartopográfia minden szaknévsoros idősíkra (1917, 1929, 1936, 1947, 1948, 1949):
# rácscellák (50–500 m), utcák, eredeti típus (1929-es típusközéppont), közös tengelyek (összes év 500 m-es cellái), DBSCAN évenként
import json, math, collections, warnings, numpy as np
warnings.filterwarnings('ignore')
from pyproj import Transformer
from sklearn.decomposition import PCA
from sklearn.cluster import DBSCAN
import os, sys
D = sys.argv[1] if len(sys.argv) > 1 else os.environ['W250_DATA']; OUT = D + 'racs/'
EVEK = [1917, 1929, 1936, 1947, 1948, 1949]; MERETEK = [50, 100, 200, 500]
F = Transformer.from_crs(4326, 23700, always_xy=True).transform; B = Transformer.from_crs(23700, 4326, always_xy=True).transform
def kulcs(lon, lat, m): x, y = F(lon, lat); return (int(x // m), int(y // m))
def poli(k, m):
    x0, y0 = k[0] * m, k[1] * m; cs = [B(x0, y0), B(x0 + m, y0), B(x0 + m, y0 + m), B(x0, y0 + m)]
    cs = [[round(a, 6), round(b, 6)] for a, b in cs]; return [cs + [cs[0]]]
def bb(p): xs = [c[0] for c in p[0]]; ys = [c[1] for c in p[0]]; return [min(xs), min(ys), max(xs), max(ys)]
OLD = json.load(open(D + 'cellatipusok_500m_eredeti.json'))['features']
SEC = sorted({s for f in OLD for s in f['properties']['profil']})
def hell(c): v = np.array([c.get(s, 0) for s in SEC], float); return np.sqrt(v / v.sum())
K = sorted({f['properties']['tipus'] for f in OLD})
CEN = np.array([np.mean([hell(f['properties']['profil']) for f in OLD if f['properties']['tipus'] == k], 0) for k in K])
tip = lambda c: K[int(np.argmin(((CEN - hell(c)) ** 2).sum(1)))]
U = json.load(open(D + 'utcak_1929.json'))
STAT = {}; RACS = {}
for ev in EVEK:
    E = json.load(open(D + f'elofizetok_{ev}.json')); AG = E['agazatok']
    P = [(t[0], t[1], AG[t[6]], t[10]) for t in E['tetelek'] if t[0] and t[6] is not None and t[6] >= 0 and AG[t[6]] in SEC]
    STAT[ev] = {'tetel': len(P)}
    for m in MERETEK:
        if ev == 1929: RACS[(ev, m)] = json.load(open(OUT + f'ipar_{m}.json')); continue      # 1929: az eredeti (teljes 1929-es szaknévsori táblából) rács marad
        C = collections.defaultdict(collections.Counter)
        for lo, la, a, _ in P: C[kulcs(lo, la, m)][a] += 1
        MIN = 30 if m == 500 else 10; feat = []
        for k, c in C.items():
            n = sum(c.values())
            if n < MIN: continue
            p = poli(k, m)
            feat.append({'type': 'Feature', 'id': len(feat), 'properties': {'tipus': tip(c), 'tetelek': n, 'profil': dict(c.most_common()), 'bb': bb(p), 'm': m}, 'geometry': {'type': 'Polygon', 'coordinates': p}})
        RACS[(ev, m)] = {'type': 'FeatureCollection', 'meret': m, 'min_tetel': MIN, 'ev': ev, 'features': feat}
    # utcák (az 1929-es utcageometrián, a konkordancia szerinti utca-azonosítóval)
    if ev != 1929:
        C = collections.defaultdict(collections.Counter)
        for _, _, a, u in P:
            if u is not None and u >= 0: C[u][a] += 1
        feat = []
        for f in U['features']:
            c = C.get(f['properties']['id']); n = sum(c.values()) if c else 0
            if n < 5: continue
            pp = dict(id=f['properties']['id'], nev=f['properties']['nev'], ker=f['properties'].get('ker'), mai=f['properties'].get('mai'), tipus=tip(c), tetelek=n, profil=dict(c.most_common()))
            feat.append({'type': 'Feature', 'id': len(feat), 'properties': pp, 'geometry': f['geometry']})
        json.dump({'type': 'FeatureCollection', 'min_tetel': 5, 'ev': ev, 'features': feat}, open(OUT + f'ipar_utca_{ev}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        STAT[ev]['utca'] = len(feat)
    STAT[ev].update({f'cella_{m}': len(RACS[(ev, m)]['features']) for m in MERETEK})
# ---- közös tengelyek: az összes év 500 m-es cellái (magánszemélyek nélkül), tételszámmal súlyozva ----
S2 = [s for s in SEC if s != 'Magánszemélyek és egyéb']
def h2(c): v = np.array([c.get(s, 0) for s in S2], float); return np.sqrt(v / v.sum()) if v.sum() else v
rows = [(ev, f) for ev in EVEK for f in RACS[(ev, 500)]['features']]
X = np.array([h2(f['properties']['profil']) for _, f in rows]); N = np.array([f['properties']['tetelek'] for _, f in rows], float)
mu = np.average(X, 0, N); pca = PCA(3).fit((X - mu) * np.sqrt(N / N.mean())[:, None]); comp = pca.components_[:2]
Sc = (X - mu) @ comp.T
# irány rögzítése: 1. tengely + = textil, 2. tengely + = pénzügy
for i, s in enumerate(['Textil, ruházat, divat', 'Pénzügy, bank, biztosítás']):
    if comp[i, S2.index(s)] < 0: comp[i] *= -1; Sc[:, i] *= -1
rng = np.random.default_rng(5); r = [[], []]
for b in range(100):
    Xb = np.array([h2(dict(zip(list(f['properties']['profil']), rng.multinomial(sum(f['properties']['profil'].values()), np.array(list(f['properties']['profil'].values())) / sum(f['properties']['profil'].values()))))) for _, f in rows])
    Sb = (Xb - mu) @ comp.T
    for i in range(2): r[i].append(np.corrcoef(Sc[:, i], Sb[:, i])[0, 1])
q1 = np.quantile(Sc[:, 0], [1 / 3, 2 / 3]); q2 = np.quantile(Sc[:, 1], [1 / 3, 2 / 3])
BIV = [['#e8e8e8', '#e4acac', '#c85a5a'], ['#b0d5df', '#ad9ea5', '#985356'], ['#64acbe', '#627f8c', '#574249']]
osz = lambda v, q: 0 if v < q[0] else (1 if v < q[1] else 2)
for (ev, f), s in zip(rows, Sc):
    f['properties'].update(ax1=round(float(s[0]), 3), ax2=round(float(s[1]), 3), biv=BIV[osz(s[1], q2)][osz(s[0], q1)])
for i in range(2):
    L = comp[i]; o = np.argsort(L); print(f'tengely {i+1}: −', [S2[j][:22] for j in o[:4]], '+', [S2[j][:22] for j in o[::-1][:4]])
TENG = dict(evr=[round(float(v), 3) for v in pca.explained_variance_ratio_[:2]], stab=[round(float(np.mean(x)), 3) for x in r], cellak=len(rows), q1=q1.tolist(), q2=q2.tolist())
print('közös tengelyek:', TENG)
# ---- kiírás ----
for (ev, m), d in RACS.items():
    fn = OUT + (f'ipar_{m}.json' if ev == 1929 else f'ipar_{ev}_{m}.json')
    json.dump(d, open(fn, 'w'), ensure_ascii=False, separators=(',', ':'))
# ---- DBSCAN évenként ----
CS = {'Ruházat, kiskereskedelem': ['Textil, ruházat, divat', 'Bőr- és cipőipar', 'Személyi szolgáltatás', 'Kereskedelem (vegyes, nagy-, bizományi)'],
      'Iroda, pénzügy, jog': ['Pénzügy, bank, biztosítás', 'Jog, közigazgatás, hatóság', 'Mérnöki, műszaki és üzleti szolgáltatás'],
      'Gép, jármű, villamos ipar': ['Gép-, vas- és fémipar', 'Közlekedés, jármű, szállítás', 'Elektromos ipar, rádió, telefon'],
      'Fa-, építő- és vegyipar': ['Fa- és bútoripar', 'Építőipar, építőanyag', 'Vegyipar, olaj, festék'],
      'Élelmiszer, vendéglátás': ['Élelmiszeripar és -kereskedelem', 'Vendéglátás, szálloda, szórakozás']}
GR = list(CS); EPS = [100, 150, 200, 300]
for ev in EVEK:
    E = json.load(open(D + f'elofizetok_{ev}.json')); AG = E['agazatok']; pts, st = [], {}
    for gi, g in enumerate(GR):
        L = [(t[0], t[1]) for t in E['tetelek'] if t[0] and t[6] is not None and t[6] >= 0 and AG[t[6]] in CS[g]]
        if len(L) < 20: continue
        X2 = np.array([F(a, b) for a, b in L]); cls = []; st[gi] = {}
        for e in EPS:
            lab = DBSCAN(eps=e, min_samples=10).fit_predict(X2); c = collections.Counter(lab[lab >= 0]); big = c.most_common(1)[0][0] if c else None
            cls.append(np.where(lab < 0, 0, np.where(lab == big, 2, 1)))
            st[gi][e] = dict(k=len(c), zaj=round(float((lab < 0).mean()), 3), nagy=round(c[big] / len(lab), 3) if c else 0)
        for i, (lo, la) in enumerate(L): pts.append([round(lo, 5), round(la, 5), gi] + [int(cls[j][i]) for j in range(len(EPS))])
    json.dump(dict(ev=ev, csoportok=GR, eps=EPS, stat=st, p=pts), open(D + f'dbscan_{ev}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    STAT[ev]['dbscan_pont'] = len(pts)
json.dump(dict(evek=STAT, tengelyek=TENG), open(D + '../205a_stat.json', 'w'), ensure_ascii=False, indent=1)
for ev in EVEK: print(ev, STAT[ev])
