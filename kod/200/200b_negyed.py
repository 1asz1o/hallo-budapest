# 200b – negyedszintű tipológia: 500 m-es hatszögek × év, Hellinger+Ward, típusonkénti bootstrap-Jaccard
import pickle, numpy as np, collections, math
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.metrics import silhouette_score
T = pickle.load(open('tetelek.pkl', 'rb'))
MAKRO = [[0, 4, 6], [2, 14, 15, 16], [1, 7, 8, 10, 12, 18], [5, 9], [3], [11, 17], [13]]
M = np.zeros((19, 7))
for i, g in enumerate(MAKRO): M[g, i] = 1
def hexid(x, y, s):  # pontos hatszögrács (pointy), s = csúcstávolság
    q = (math.sqrt(3) / 3 * x - y / 3) / s; r = (2 / 3 * y) / s
    xx, zz = q, r; yy = -xx - zz; rx, ry, rz = round(xx), round(yy), round(zz)
    dx, dy, dz = abs(rx - xx), abs(ry - yy), abs(rz - zz)
    if dx > dy and dx > dz: rx = -ry - rz
    elif dy > dz: ry = -rx - rz
    else: rz = -rx - ry
    return (rx, rz)
rng = np.random.default_rng(3)
def F(C, mode): 
    C = np.array(C, float); C = C @ M if mode == 'm' else C
    return np.sqrt(C / C.sum(1, keepdims=True))
for S, MIN in [(290, 40), (290, 80), (400, 80)]:
    cells = collections.defaultdict(lambda: np.zeros(19))
    for ev, L in T.items():
        for d in L:
            if 0 <= d['a'] < 19: cells[(ev, hexid(d['x'], d['y'], S))][d['a']] += 1
    keys = [k for k, c in cells.items() if c.sum() >= MIN]; C0 = [cells[k] for k in keys]
    for mode in ['m', 'f']:
        X = F(C0, mode); n = len(X)
        for k in [4, 5, 6, 7]:
            lab = fcluster(linkage(X, 'ward'), k, 'maxclust'); jac = collections.defaultdict(list)
            for b in range(40):
                cb = [rng.multinomial(int(c.sum()), c / c.sum()) for c in C0]
                lb = fcluster(linkage(F(cb, mode), 'ward'), k, 'maxclust')
                for t in range(1, k + 1):
                    A = set(np.where(lab == t)[0]); jac[t].append(max(len(A & set(np.where(lb == s)[0])) / len(A | set(np.where(lb == s)[0])) for s in range(1, k + 1)))
            js = [round(float(np.mean(jac[t])), 2) for t in range(1, k + 1)]
            print(f'hex {S*math.sqrt(3):.0f}m MIN {MIN} {mode} K{k} n{n} sil {silhouette_score(X, lab):.3f} Jaccard {js} méret {[int((lab==t).sum()) for t in range(1,k+1)]}')
