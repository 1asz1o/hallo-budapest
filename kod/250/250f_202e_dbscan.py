# 202e – rács nélküli sűrűségalapú klaszterezés (DBSCAN, HDBSCAN) az 1929-es szaknévsori tételeken, ágazatcsoportonként
import json, numpy as np, collections
from pyproj import Transformer
from sklearn.cluster import DBSCAN, HDBSCAN
from scipy.spatial import cKDTree
D = '/home/claude/w250/site/data/'
E = json.load(open(D + 'elofizetok_1929.json')); AG = E['agazatok']
F = Transformer.from_crs(4326, 23700, always_xy=True).transform
CS = {'Ruházat, kiskereskedelem': ['Textil, ruházat, divat', 'Bőr- és cipőipar', 'Személyi szolgáltatás', 'Kereskedelem (vegyes, nagy-, bizományi)'],
      'Iroda, pénzügy, jog': ['Pénzügy, bank, biztosítás', 'Jog, közigazgatás, hatóság', 'Mérnöki, műszaki és üzleti szolgáltatás'],
      'Gép, jármű, villamos ipar': ['Gép-, vas- és fémipar', 'Közlekedés, jármű, szállítás', 'Elektromos ipar, rádió, telefon'],
      'Fa-, építő- és vegyipar': ['Fa- és bútoripar', 'Építőipar, építőanyag', 'Vegyipar, olaj, festék'],
      'Élelmiszer, vendéglátás': ['Élelmiszeripar és -kereskedelem', 'Vendéglátás, szálloda, szórakozás']}
for g in CS.values():
    for a in g: assert a in AG, a
P = collections.defaultdict(list)
for t in E['tetelek']:
    if t[6] is None or t[6] < 0 or not t[0]: continue
    for g, L in CS.items():
        if AG[t[6]] in L: P[g].append(F(t[0], t[1]) + (t[0], t[1]))
OUT = {'csoportok': {g: len(v) for g, v in P.items()}, 'dbscan': {}, 'hdbscan': {}, 'kdist': {}}
MS = 10
for g, L in P.items():
    X = np.array([(a, b) for a, b, _, _ in L])
    # 10. legközelebbi szomszéd távolsága (eps-választás segédlete)
    d = cKDTree(X).query(X, MS + 1)[0][:, -1]; OUT['kdist'][g] = {q: round(float(np.percentile(d, q))) for q in (25, 50, 75, 90)}
    OUT['dbscan'][g] = {}
    for eps in (100, 150, 200, 300, 400):
        lab = DBSCAN(eps=eps, min_samples=MS).fit_predict(X); c = collections.Counter(lab[lab >= 0])
        big = c.most_common(1)[0][1] / len(X) if c else 0
        OUT['dbscan'][g][eps] = dict(klaszter=len(c), zaj=round(float((lab < 0).mean()), 3), legnagyobb_arany=round(float(big), 3))
    h = HDBSCAN(min_cluster_size=15, min_samples=MS).fit_predict(X); c = collections.Counter(h[h >= 0])
    OUT['hdbscan'][g] = dict(klaszter=len(c), zaj=round(float((h < 0).mean()), 3), legnagyobb_arany=round(float(c.most_common(1)[0][1] / len(X)), 3) if c else 0)
    print(g, len(X), 'k-dist', OUT['kdist'][g], '\n   DBSCAN', OUT['dbscan'][g], '\n   HDBSCAN', OUT['hdbscan'][g])
json.dump(OUT, open('202e_dbscan.json', 'w'), ensure_ascii=False, indent=1)
