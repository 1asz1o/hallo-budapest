# 202c – folytonos alternatíva ugyanarra a 104 cellára: PCA a Hellinger-profilokon (magánszemélyek nélkül), stabilitás
import json, numpy as np, collections
from sklearn.decomposition import PCA
D = '/home/claude/work/site/data/'
F = json.load(open(D + 'cellatipusok_500m.json'))['features']
SEC = [s for s in F[0]['properties']['profil'] if s != 'Magánszemélyek és egyéb']
C = np.array([[f['properties']['profil'].get(s, 0) for s in SEC] for f in F], float); N = C.sum(1)
H = lambda C: np.sqrt(C / C.sum(1, keepdims=True))
X = H(C); w = N / N.mean(); mu = np.average(X, 0, N)
pca = PCA(3).fit((X - mu) * np.sqrt(w)[:, None]); S = (X - mu) @ pca.components_.T
print('magyarázott', np.round(pca.explained_variance_ratio_, 3))
for i in range(2):
    L = pca.components_[i]; o = np.argsort(L)
    print(f'PC{i+1} −:', [(SEC[j][:24], round(L[j], 2)) for j in o[:4]], '+:', [(SEC[j][:24], round(L[j], 2)) for j in o[::-1][:4]])
rng = np.random.default_rng(3); r = collections.defaultdict(list)
for b in range(200):
    Sb = (H(np.array([rng.multinomial(int(c.sum()), c / c.sum()) for c in C])) - mu) @ pca.components_.T
    for i in range(3): r[i].append(np.corrcoef(S[:, i], Sb[:, i])[0, 1])
print('stabilitás r', [round(float(np.mean(r[i])), 3) for i in range(3)])
T = np.array([f['properties']['tipus'] for f in F])
for t in range(1, 7): print('típus', t, np.round(S[T == t, :2].mean(0), 3), np.round(S[T == t, :2].std(0), 3))
json.dump(dict(evr=pca.explained_variance_ratio_.tolist(), stab=[float(np.mean(r[i])) for i in range(3)], S=S[:, :2].tolist(), SEC=SEC, comp=pca.components_[:2].tolist()), open('202c_tengelyek.json', 'w'), ensure_ascii=False)
