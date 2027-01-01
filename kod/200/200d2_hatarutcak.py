import pickle, numpy as np, collections, json
from scipy.spatial import cKDTree
from scipy.stats import wilcoxon
exec(open('200d_kerulethatar.py').read().split('OUT = {}')[0])
rec = []
for ev in sorted(T):
    U = egysegek(ev, 'forras'); C = np.array([(v[2], v[3]) for v in U]); H = np.array([v[4] for v in U]); tr = cKDTree(C)
    by = collections.defaultdict(list)
    for i, v in enumerate(U): by[v[0]].append(i)
    S = lambda a, b: 1 - np.sqrt(0.5 * ((H[a] - H[b]) ** 2).sum())
    for u, ix in by.items():
        for a in ix:
            for b in ix:
                if a < b and U[a][1] != U[b][1] and np.linalg.norm(C[a] - C[b]) < 1500:
                    own = []
                    for z in (a, b):
                        nb = [j for j in tr.query_ball_point(C[z], 600) if U[j][1] == U[z][1] and U[j][0] != u]
                        if nb: own.append(np.mean([S(z, j) for j in nb]))
                    if own: rec.append(dict(ev=ev, u=u, k=f'{U[a][1]}/{U[b][1]}', kozte=float(S(a, b)), sajat=float(np.mean(own))))
d = np.array([r['kozte'] - r['sajat'] for r in rec])
print('páros esetek:', len(rec), 'utcák:', len(set(r['u'] for r in rec)), 'átlag kozte', round(np.mean([r['kozte'] for r in rec]), 3), 'sajat', round(np.mean([r['sajat'] for r in rec]), 3))
print('különbség átlag', round(d.mean(), 3), 'pozitív arány', round((d > 0).mean(), 2), 'Wilcoxon p', wilcoxon(d).pvalue)
# utcánként összesítve (ismételt évek miatt): utca-szintű átlag különbség
g = collections.defaultdict(list)
for r in rec: g[(r['u'], r['k'])].append(r['kozte'] - r['sajat'])
du = np.array([np.mean(v) for v in g.values()]); print('utca-szinten:', len(du), 'pozitív', round((du > 0).mean(), 2), 'Wilcoxon p', wilcoxon(du).pvalue)
cnt = collections.Counter(r['u'] for r in rec)
for (u, k), v in sorted(g.items(), key=lambda z: -len(z[1]))[:25]: print(f'{u:28s} {k:10s} évek {len(v)} különbség {np.mean(v):+.3f}')
json.dump(rec, open('200d2_hatarutcak.json', 'w'), ensure_ascii=False)
