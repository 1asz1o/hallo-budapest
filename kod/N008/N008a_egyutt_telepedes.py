# N008a – ágazati együtt-telepedés (co-location quotient, CLQ) öt évre: 1917, 1929, 1936, 1947, 1949
# CLQ(A→B) = (A pontok k legközelebbi szomszédja közt a B-k aránya) / (N_B / (N−1))  [Leslie–Kronenfeld 2011, k-szomszédos változat]
# Szignifikancia: az ágazati címkék véletlen átrendezése a helyek megtartásával (199×). Csak házszámpontos geokódú, ágazattal ismert tételek.
import json, collections
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy.stats import spearmanr
D = '/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/'; OUT = '/home/claude/N008/out/'
import os; os.makedirs(OUT, exist_ok=True)
EVEK = [1917, 1929, 1936, 1947, 1949]; K = 10; NSIM = 199
KI = ('Besorolatlan', 'Magánszemélyek és egyéb')
rng = np.random.default_rng(8)
def load(y, csak_szak=False):
    S = json.load(open(D + f'elofizetok_{y}.json')); M = S['mezok']; A = S['agazatok']
    ia, ih, ir = M.index('agazat'), M.index('hazszampontos'), M.index('rovatok')
    rows = []
    for r in S['tetelek']:
        if r[ia] < 0 or A[r[ia]] in KI or r[ih] != 1: continue
        szak = str(r[ir]).startswith('szaknévsor') or (y == 1929 and bool(r[ir]))
        if csak_szak and not szak: continue
        rows.append((r[M.index('lon')], r[M.index('lat')], A[r[ia]]))
    return pd.DataFrame(rows, columns=['lon', 'lat', 'ag'])
def clq(df):
    xy = np.c_[(df.lon - 19.05) * 75500, (df.lat - 47.5) * 111200]
    # kis zaj az azonos koordinátájú tételek közti sorrend véletlenítésére
    xy = xy + rng.normal(0, 0.01, xy.shape)
    _, nb = cKDTree(xy).query(xy, k=K + 1); nb = nb[:, 1:]
    cats = sorted(df.ag.unique()); ci = {c: i for i, c in enumerate(cats)}; lab = df.ag.map(ci).values; N = len(lab)
    def mat(lb):
        C = np.zeros((len(cats), len(cats)))
        nl = lb[nb]
        for a in range(len(cats)):
            m = lb == a
            if m.sum(): C[a] = np.bincount(nl[m].ravel(), minlength=len(cats)) / (m.sum() * K)
        nB = np.bincount(lb, minlength=len(cats))
        exp = nB / (N - 1); return C / exp[None, :]
    obs = mat(lab); sims = np.array([mat(rng.permutation(lab)) for _ in range(NSIM)])
    p_hi = (1 + (sims >= obs).sum(0)) / (NSIM + 1); p_lo = (1 + (sims <= obs).sum(0)) / (NSIM + 1)
    n = pd.Series(np.bincount(lab, minlength=len(cats)), index=cats)
    return pd.DataFrame(obs, index=cats, columns=cats), pd.DataFrame(p_hi, index=cats, columns=cats), pd.DataFrame(p_lo, index=cats, columns=cats), n
ST = {}; R = {}
for valt in ('teljes', 'csak_szaknevsor'):
    for y in EVEK:
        df = load(y, valt == 'csak_szaknevsor')
        if len(df) < 1500: continue
        C, ph, pl, n = clq(df); R[(valt, y)] = (C, ph, pl, n)
        ST[f'{valt}_{y}'] = dict(n=len(df), agazat_n=n.to_dict())
        print(valt, y, len(df))
# összevetés: azonos ágazatpárok log CLQ-ja évek között (legalább 100 elemű ágazatok, A≠B)
def vec(C, n):
    big = n[n >= 100].index; C = C.loc[big, big]
    return {(a, b): np.log(max(C.loc[a, b], 0.05)) for a in big for b in big if a != b}
ST['stabilitas'] = {}
for valt in ('teljes', 'csak_szaknevsor'):
    ys = [y for y in EVEK if (valt, y) in R]
    for y0, y1 in zip(ys, ys[1:]):
        v0, v1 = vec(R[(valt, y0)][0], R[(valt, y0)][3]), vec(R[(valt, y1)][0], R[(valt, y1)][3]); ks = sorted(set(v0) & set(v1))
        ST['stabilitas'][f'{valt} {y0}→{y1}'] = dict(par=len(ks), spearman=round(float(spearmanr([v0[k] for k in ks], [v1[k] for k in ks])[0]), 3))
    if ys:
        v0, v1 = vec(R[(valt, ys[0])][0], R[(valt, ys[0])][3]), vec(R[(valt, ys[-1])][0], R[(valt, ys[-1])][3]); ks = sorted(set(v0) & set(v1))
        ST['stabilitas'][f'{valt} {ys[0]}→{ys[-1]}'] = dict(par=len(ks), spearman=round(float(spearmanr([v0[k] for k in ks], [v1[k] for k in ks])[0]), 3))
print(json.dumps(ST['stabilitas'], ensure_ascii=False, indent=0))
# szignifikáns vonzások (CLQ ≥ 1,25, p ≤ 0,01, A≠B, mindkét ágazat ≥ 100 elem) és taszítások (CLQ ≤ 0,8, p ≤ 0,01), évenként
for y in EVEK:
    if ('teljes', y) not in R: continue
    C, ph, pl, n = R[('teljes', y)]; big = n[n >= 100].index
    att = [(a, b, round(C.loc[a, b], 2)) for a in big for b in big if a != b and C.loc[a, b] >= 1.25 and ph.loc[a, b] <= 0.01]
    rep = [(a, b, round(C.loc[a, b], 2)) for a in big for b in big if a != b and C.loc[a, b] <= 0.8 and pl.loc[a, b] <= 0.01]
    self_ = {a: round(C.loc[a, a], 2) for a in big}
    ST[f'teljes_{y}'].update(vonzas=sorted(att, key=lambda x: -x[2]), taszitas=sorted(rep, key=lambda x: x[2]), onvonzas=self_)
    C.round(3).to_csv(OUT + f'N008_clq_{y}.csv', sep=';')
# tartós vonzások: minden évben szignifikáns vonzás
pairs = None
for y in EVEK:
    s = {(a, b) for a, b, _ in ST[f'teljes_{y}']['vonzas']}; pairs = s if pairs is None else pairs & s
ST['tartos_vonzas'] = sorted(f'{a} → {b}' for a, b in pairs)
print('tartós', ST['tartos_vonzas'])
for y in EVEK: print(y, len(ST[f'teljes_{y}']['vonzas']), ST[f'teljes_{y}']['vonzas'][:6]); print('   önvonzás', dict(sorted(ST[f'teljes_{y}']['onvonzas'].items(), key=lambda x: -x[1])[:6]))
json.dump(ST, open(OUT + 'N008_stat.json', 'w'), ensure_ascii=False, indent=1, default=str)
