# 202b – rácsállás (MAUP): ugyanaz az eljárás 250 m-rel eltolt 500 m-es rácson; tételszintű típusegyezés
import json, math, collections, numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.optimize import linear_sum_assignment
from sklearn.metrics import adjusted_rand_score
D = '/home/claude/work/site/data/'
E = json.load(open(D + 'elofizetok_1929.json')); AG = E['agazatok']
SEC = list(json.load(open(D + 'cellatipusok_500m.json'))['features'][0]['properties']['profil'].keys())
print('hiányzó szektornevek:', [s for s in SEC if s not in AG])
P = [(t[0], t[1], AG[t[6]]) for t in E['tetelek'] if t[6] is not None and t[6] >= 0 and AG[t[6]] in SEC and t[0]]
print('tételek', len(P))
LAT0 = 47.5; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110540
H = lambda C: np.sqrt(C / C.sum(1, keepdims=True))
def run(dx, dy):
    C = collections.defaultdict(lambda: np.zeros(len(SEC)))
    key = lambda p: (int(((p[0] - 18.9) * KX + dx) // 500), int(((p[1] - 47.35) * KY + dy) // 500))
    for p in P: C[key(p)][SEC.index(p[2])] += 1
    cells = [c for c, v in C.items() if v.sum() >= 30]; X = H(np.array([C[c] for c in cells]))
    lab = fcluster(linkage(X, 'ward'), 6, 'maxclust'); cent = np.array([X[lab == k].mean(0) for k in range(1, 7)])
    return dict(zip(cells, lab)), key, cent, len(cells)
base, kb, cb, nb = run(0, 0)
print('alaprács cellák', nb)
OUT = {}
for nm, (dx, dy) in {'kelet_250': (250, 0), 'eszak_250': (0, 250), 'atlos_250': (250, 250)}.items():
    m, k, c, n = run(dx, dy)
    # típuscímkék egyeztetése centroidok alapján (Hungarian)
    cost = ((cb[:, None, :] - c[None, :, :]) ** 2).sum(2); r, s = linear_sum_assignment(cost); mp = {s[i] + 1: r[i] + 1 for i in range(6)}
    a, b = [], []
    for p in P:
        x, y = base.get(kb(p)), m.get(k(p))
        if x and y: a.append(x); b.append(mp[y])
    a, b = np.array(a), np.array(b)
    OUT[nm] = dict(cellak=n, tetel=len(a), azonos_tipus=round(float((a == b).mean()), 3), ari=round(float(adjusted_rand_score(a, b)), 3),
                   tipusonkent={t: round(float((b[a == t] == t).mean()), 3) for t in range(1, 7) if (a == t).sum()})
    print(nm, OUT[nm])
json.dump(OUT, open('202b_racseltolas.json', 'w'), indent=1)
