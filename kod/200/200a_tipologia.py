# 200a – utcatipológia 1906–1950: közös típusrendszer (Hellinger + Ward), K-választás, stabilitás
import pickle, json, collections, numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.metrics import silhouette_score, adjusted_rand_score
T = pickle.load(open('tetelek.pkl', 'rb'))
AG = json.load(open('/home/claude/work/site/data/elofizetok_1929.json'))['agazatok']
NA = 19; MIN = 20
rows, X, N = [], [], []
for ev, L in T.items():
    g = collections.defaultdict(list)
    for d in L:
        if 0 <= d['a'] < NA: g[d['u']].append(d)
    for u, P in g.items():
        if len(P) < MIN: continue
        c = np.bincount([p['a'] for p in P], minlength=NA)
        kk = collections.Counter(p['k'] for p in P if p['k'])
        rows.append(dict(ev=ev, u=u, n=len(P), k=kk.most_common(1)[0][0] if kk else None, kerek=dict(kk),
                         cx=float(np.mean([p['x'] for p in P])), cy=float(np.mean([p['y'] for p in P])),
                         lon=float(np.mean([p['lon'] for p in P])), lat=float(np.mean([p['lat'] for p in P])), cnt=c.tolist()))
        X.append(np.sqrt(c / c.sum())); N.append(len(P))
X = np.array(X); print('egységek (utca×év):', len(X), collections.Counter(r['ev'] for r in rows))
Z = linkage(X, 'ward')
rng = np.random.default_rng(200)
res = {}
for k in range(3, 13):
    lab = fcluster(Z, k, 'maxclust'); s = silhouette_score(X, lab)
    # stabilitás: tételek újramintavételezése utcánként (multinomiális), újraklaszterezés, ARI
    aris = []
    for b in range(20):
        Xb = []
        for r in rows:
            c = np.array(r['cnt']); cb = rng.multinomial(c.sum(), c / c.sum()); Xb.append(np.sqrt(cb / cb.sum()))
        lb = fcluster(linkage(np.array(Xb), 'ward'), k, 'maxclust'); aris.append(adjusted_rand_score(lab, lb))
    res[k] = (round(float(s), 3), round(float(np.mean(aris)), 3))
    print(k, 'sziluett', res[k][0], 'stabilitás(ARI)', res[k][1])
pickle.dump(dict(rows=rows, X=X, Z=Z, res=res), open('200a_alap.pkl', 'wb'))
