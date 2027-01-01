import pickle, numpy as np, collections, sys
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.metrics import silhouette_score
B = pickle.load(open('200a_alap.pkl', 'rb')); rows = B['rows']
MAKRO = [[0, 4, 6], [2, 14, 15, 16], [1, 7, 8, 10, 12, 18], [5, 9], [3], [11, 17], [13]]
M = np.zeros((19, 7))
for i, g in enumerate(MAKRO): M[g, i] = 1
NEV = ['Pénzügy, jog, irodák', 'Kereskedelem, ruházat', 'Ipar', 'Élelmiszer, vendéglátás', 'Egészségügy', 'Közlekedés, nyersanyag', 'Oktatás, kultúra, egyház']
rng = np.random.default_rng(7)
def F(C): C = np.array(C, float) @ M; return np.sqrt(C / C.sum(1, keepdims=True))
for MIN in [30, 40]:
    R = [r for r in rows if r['n'] >= MIN]; C0 = [r['cnt'] for r in R]; X = F(C0); n = len(R)
    for k in [4, 5, 6]:
        lab = fcluster(linkage(X, 'ward'), k, 'maxclust')
        co = np.zeros((n, n)); jac = collections.defaultdict(list)
        for b in range(60):
            cb = [rng.multinomial(sum(c), np.array(c) / sum(c)) for c in C0]
            lb = fcluster(linkage(F(cb), 'ward'), k, 'maxclust')
            co += (lb[:, None] == lb[None, :])
            for t in range(1, k + 1):
                A = set(np.where(lab == t)[0]); jac[t].append(max(len(A & set(np.where(lb == s)[0])) / len(A | set(np.where(lb == s)[0])) for s in range(1, k + 1)))
        co /= 60
        cons = np.array([co[i, lab == lab[i]].mean() for i in range(n)])
        print(f'MIN {MIN} K {k} n {n} sziluett {silhouette_score(X, lab):.3f} | biztos (konsz≥0,7): {np.mean(cons >= .7):.2f}')
        P = (np.array(C0, float) @ M); base = P.sum(0) / P.sum()
        for t in range(1, k + 1):
            ix = lab == t; prof = P[ix].sum(0) / P[ix].sum(); lq = prof / base
            top = ', '.join(f'{NEV[j]} {lq[j]:.1f}×' for j in np.argsort(-lq)[:3])
            print(f'   típus {t}: {ix.sum():4d} utca-év, Jaccard {np.mean(jac[t]):.2f}, konsz {cons[ix].mean():.2f} | {top}')
