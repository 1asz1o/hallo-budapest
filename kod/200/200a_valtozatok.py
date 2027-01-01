import pickle, numpy as np, collections
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.metrics import silhouette_score, adjusted_rand_score
from sklearn.decomposition import PCA
B = pickle.load(open('200a_alap.pkl', 'rb')); rows = B['rows']
MAKRO = [[0, 4, 6], [2, 14, 15, 16], [1, 7, 8, 10, 12, 18], [5, 9], [3], [11, 17], [13]]   # 7 üzleti főcsoport (105)
M = np.zeros((19, 7))
for i, g in enumerate(MAKRO):
    for a in g: M[a, i] = 1
rng = np.random.default_rng(1)
def feat(cnts, mode, evs):
    C = np.array(cnts, float)
    if mode.startswith('m'): C = C @ M
    P = C / C.sum(1, keepdims=True)
    if 'rel' in mode:  # évenkénti városi profilhoz viszonyítva: log(LQ), simítva
        out = np.zeros_like(P)
        for ev in set(evs):
            ix = np.array([e == ev for e in evs]); base = C[ix].sum(0) / C[ix].sum()
            out[ix] = np.log((C[ix] + 0.5) / (C[ix].sum(1, keepdims=True) + 0.5 * C.shape[1]) / base)
        return out
    return np.sqrt(P)
def run(mode, MIN, k, pca=None):
    R = [r for r in rows if r['n'] >= MIN]; evs = [r['ev'] for r in R]
    X = feat([r['cnt'] for r in R], mode, evs)
    if pca: X = PCA(pca, random_state=0).fit_transform(X)
    lab = fcluster(linkage(X, 'ward'), k, 'maxclust'); s = silhouette_score(X, lab)
    aris = []
    for b in range(15):
        cb = [rng.multinomial(sum(r['cnt']), np.array(r['cnt']) / sum(r['cnt'])) for r in R]
        Xb = feat(cb, mode, evs)
        if pca: Xb = PCA(pca, random_state=0).fit_transform(Xb)
        aris.append(adjusted_rand_score(lab, fcluster(linkage(Xb, 'ward'), k, 'maxclust')))
    return len(R), round(float(s), 3), round(float(np.mean(aris)), 3), sorted(collections.Counter(lab).values(), reverse=True)
for mode in ['m', 'mrel', 'f', 'frel']:
    for MIN in [20, 40]:
        for k in [3, 4, 5, 6, 8]:
            print(mode, MIN, k, run(mode, MIN, k))
