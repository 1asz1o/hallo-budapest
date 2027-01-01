# 202a – az 1929-es övezettípusok (038) kritikai próbái: reprodukció, stabilitás, K, rácsállás, magánszemélyek
import json, math, collections, numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.metrics import adjusted_rand_score, silhouette_score
D = '/home/claude/work/site/data/'
F = json.load(open(D + 'cellatipusok_500m.json'))['features']
SEC = list(F[0]['properties']['profil'].keys())
C0 = np.array([[f['properties']['profil'].get(s, 0) for s in SEC] for f in F], float); T0 = np.array([f['properties']['tipus'] for f in F])
H = lambda C: np.sqrt(C / C.sum(1, keepdims=True))
lab = fcluster(linkage(H(C0), 'ward'), 6, 'maxclust')
print('reprodukció ARI az eredeti típusokkal:', round(adjusted_rand_score(T0, lab), 3), '| sectors', len(SEC))
OUT = {'reprodukcio_ari': adjusted_rand_score(T0, lab)}
# 1. stabilitás (multinomiális bootstrap a cellák tételein)
rng = np.random.default_rng(29); jac = collections.defaultdict(list); aris = []
for b in range(200):
    cb = np.array([rng.multinomial(int(c.sum()), c / c.sum()) for c in C0]); lb = fcluster(linkage(H(cb), 'ward'), 6, 'maxclust')
    aris.append(adjusted_rand_score(T0, lb))
    for t in range(1, 7):
        A = set(np.where(T0 == t)[0]); jac[t].append(max(len(A & set(np.where(lb == s)[0])) / len(A | set(np.where(lb == s)[0])) for s in range(1, 7)))
OUT['stabilitas'] = {'ari': round(float(np.mean(aris)), 3), 'jaccard': {t: round(float(np.mean(jac[t])), 3) for t in range(1, 7)}, 'cella': {t: int((T0 == t).sum()) for t in range(1, 7)}, 'tetel': {t: int(C0[T0 == t].sum()) for t in range(1, 7)}}
print('stabilitás', OUT['stabilitas'])
# 2. K választás
OUT['sziluett'] = {k: round(float(silhouette_score(H(C0), fcluster(linkage(H(C0), 'ward'), k, 'maxclust'))), 3) for k in range(2, 11)}
print('sziluett K:', OUT['sziluett'])
# 3. magánszemélyek kategória hatása: ugyanez nélküle
iM = SEC.index('Magánszemélyek és egyéb'); C1 = np.delete(C0, iM, 1)
l1 = fcluster(linkage(H(C1), 'ward'), 6, 'maxclust'); OUT['magan_nelkul_ari'] = round(float(adjusted_rand_score(T0, l1)), 3)
OUT['magan_arany_tipusonkent'] = {t: round(float(C0[T0 == t, iM].sum() / C0[T0 == t].sum()), 3) for t in range(1, 7)}
print('magánszemélyek nélkül ARI', OUT['magan_nelkul_ari'], 'magán arány', OUT['magan_arany_tipusonkent'])
json.dump(OUT, open('202a_kritika.json', 'w'), ensure_ascii=False, indent=1)
