
# k272_lib.py – helyi (földrajzilag súlyozott) logit: értelmiségi lakó ~ log bérjövedelem, adaptív bisquare kernel
# A becslés azonos az mgwr GWR (binomiális) eredményével azonos sávszélességnél (ellenőrizve: r = 1,0; AICc 10897,5).
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
LK = pd.read_pickle('.cache/k272_lakok_BELSO.pkl').reset_index(drop=True)
LB0 = LK[LK.ev == 1929].lber.mean()
def adat(ev, perm_rng=None):
    d = LK[LK.ev == ev].reset_index(drop=True)
    H = d.groupby('haz_id').agg(x=('x', 'first'), y=('y', 'first')).reset_index()
    if perm_rng is not None:  # a házak helyének véletlen átrendezése, a lakók a házukkal maradnak
        H[['x', 'y']] = H[['x', 'y']].values[perm_rng.permutation(len(H))]
    d = d.drop(columns=['x', 'y']).merge(H, on='haz_id', how='left')
    C = np.c_[d.x.values, d.y.values] / 1000.0
    X = np.c_[np.ones(len(d)), d.lber.values - LB0]; Y = d.ert.values.astype(float)
    return d, H, C, X, Y
def lfit(X, Y, w, iters=30):
    b = np.zeros(X.shape[1]); I = np.eye(X.shape[1])
    for _ in range(iters):
        eta = X @ b; p = 1 / (1 + np.exp(-eta)); v = np.clip(p * (1 - p), 1e-9, None)
        z = eta + (Y - p) / v; Wv = w * v
        A = X.T @ (Wv[:, None] * X); bn = np.linalg.lstsq(A + 1e-9 * I, X.T @ (Wv * z), rcond=None)[0]
        if np.max(np.abs(bn - b)) < 1e-7: b = bn; break
        b = bn
    eta = X @ b; p = 1 / (1 + np.exp(-eta)); v = p * (1 - p)
    A = X.T @ ((w * v)[:, None] * X); Bm = X.T @ ((w ** 2 * v)[:, None] * X); Ai = np.linalg.pinv(A)
    return b, Ai @ Bm @ Ai, Ai
def helyi(C, X, Y, tree, centers, k):
    dist, idx = tree.query(centers, k=k); p_ = X.shape[1]
    out_b = np.zeros((len(centers), p_)); out_se = np.zeros((len(centers), p_)); Ais = []
    for j in range(len(centers)):
        h = max(dist[j, -1], 1e-3) * (1 + 1e-6); w = (1 - (dist[j] / h) ** 2) ** 2
        b, V, Ai = lfit(X[idx[j]], Y[idx[j]], w)
        out_b[j] = b; out_se[j] = np.sqrt(np.diag(V)); Ais.append(Ai)
    return out_b, out_se, Ais
def aicc(d, H, C, X, Y, tree, k):
    Hc = np.c_[H.x.values, H.y.values] / 1000.0
    B, SE, Ais = helyi(C, X, Y, tree, Hc, k)
    pos = pd.Series(np.arange(len(H)), index=H.haz_id).loc[d.haz_id].values
    eta = np.einsum('ij,ij->i', X, B[pos]); p = 1 / (1 + np.exp(-eta)); v = p * (1 - p)
    lev = np.einsum('ij,ijk,ik->i', X, np.stack(Ais)[pos], X) * v
    ll = np.sum(Y * np.log(p) + (1 - Y) * np.log(1 - p)); enp = lev.sum(); n = len(Y)
    return -2 * ll + 2 * enp + 2 * enp * (enp + 1) / (n - enp - 1), ll, enp, B, SE
