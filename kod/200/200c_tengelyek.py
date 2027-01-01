# 200c – folytonos gradiensek: PCA a Hellinger-profilokon (utca×év, ≥20 üzleti tétel), bootstrap-stabilitás
import pickle, json, numpy as np, collections
from sklearn.decomposition import PCA
B = pickle.load(open('200a_alap.pkl', 'rb')); rows = B['rows']
AG = json.load(open('/home/claude/work/site/data/elofizetok_1929.json'))['agazatok'][:19]
W = np.array([r['n'] for r in rows], float)
def F(C): C = np.array(C, float); return np.sqrt(C / C.sum(1, keepdims=True))
X = F([r['cnt'] for r in rows]); mu = np.average(X, 0, W)
pca = PCA(4).fit((X - mu) * np.sqrt(W / W.mean())[:, None])
S = (X - mu) @ pca.components_.T
print('magyarázott variancia', np.round(pca.explained_variance_ratio_, 3))
for i in range(3):
    L = pca.components_[i]; o = np.argsort(L)
    print(f'PC{i+1}  −:', ', '.join(f'{AG[j][:22]} {L[j]:.2f}' for j in o[:4]), ' | +:', ', '.join(f'{AG[j][:22]} {L[j]:.2f}' for j in o[::-1][:4]))
rng = np.random.default_rng(5); cors = collections.defaultdict(list)
for b in range(40):
    Xb = F([rng.multinomial(sum(r['cnt']), np.array(r['cnt']) / sum(r['cnt'])) for r in rows])
    Sb = (Xb - mu) @ pca.components_.T
    for i in range(3): cors[i].append(np.corrcoef(S[:, i], Sb[:, i])[0, 1])
print('pontszám-stabilitás (r, tétel-újramintavétel):', [round(float(np.mean(cors[i])), 3) for i in range(3)])
for i, r in enumerate(rows): r['pc'] = [round(float(v), 4) for v in S[i, :3]]
pickle.dump(dict(rows=rows, comp=pca.components_, mu=mu, evr=pca.explained_variance_ratio_), open('200c_pca.pkl', 'wb'))
# évenkénti átlag
for ev in sorted(set(r['ev'] for r in rows)):
    R = [r for r in rows if r['ev'] == ev]; w = np.array([r['n'] for r in R])
    print(ev, len(R), np.round(np.average([r['pc'] for r in R], 0, w), 3))
# szélsők 1929
R = sorted([r for r in rows if r['ev'] == 1929], key=lambda r: r['pc'][0])
print('PC1 min:', [(r['u'], r['n']) for r in R[:6]]); print('PC1 max:', [(r['u'], r['n']) for r in R[-6:]])
R = sorted([r for r in rows if r['ev'] == 1929], key=lambda r: r['pc'][1])
print('PC2 min:', [(r['u'], r['n']) for r in R[:6]]); print('PC2 max:', [(r['u'], r['n']) for r in R[-6:]])
