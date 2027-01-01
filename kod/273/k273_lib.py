
# k273_lib.py – városrészek rangja 1906–1950: cellatábla, rang, átmenetek, szomszédság
import json, numpy as np, pandas as pd, shapely
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import unary_union
R = r'C:\Users\ffuk\Downloads\AI_BP_TELEFON'; D = R + r'\08_honlap\hallo-budapest\data'
EVEK = [1906, 1917, 1929, 1936, 1947, 1950]; EVEK_PLUSZ = [1945, 1946]
MAGAS = ['Egészségügy', 'Jog, közigazgatás, hatóság', 'Pénzügy, bank, biztosítás', 'Mérnöki, műszaki és üzleti szolgáltatás']
NEM = ['Magánszemélyek és egyéb', 'Besorolatlan']
TR = Transformer.from_crs('EPSG:4326', 'EPSG:23700', always_xy=True)
def keruletek():
    return [(f['properties'].get('kerulet'), shape(f['geometry'])) for f in json.load(open(D + r'\keruletek_1929.json', encoding='utf-8'))['features']]
def terulet():
    return unary_union([g for _, g in keruletek()])
def szemely_rekordok():
    RE = pd.read_csv(R + r'\10_halozat\N012\N012_rekord_entitas_BELSO.csv', sep=';', dtype=str, usecols=lambda c: c in ('forras', 'entitas', 'rec_id'))
    t = RE[RE.forras == 'telefonkonyv']
    return set(t.rec_id), set(t[t.entitas.str.startswith('S')].rec_id)
def pontok(ev, osszes, szem, ter):
    S = json.load(open(D + rf'\elofizetok_{ev}.json', encoding='utf-8')); M, A = S['mezok'], S['agazatok']
    df = pd.DataFrame([dict(zip(M, t)) for t in S['tetelek']])
    df['rec_id'] = f'T{ev}:' + df['id'].astype(str)
    info = dict(ev=ev, tetel=len(df), n012ben=float(df.rec_id.isin(osszes).mean()))
    df = df[df.rec_id.isin(szem)].copy(); info['szemely'] = len(df)
    bent = shapely.contains_xy(ter, df.lon.values.astype(float), df.lat.values.astype(float)); df = df[bent]; info['teruleten'] = len(df)
    x, y = TR.transform(df.lon.values.astype(float), df.lat.values.astype(float))
    ag = pd.to_numeric(df.agazat, errors='coerce').fillna(-1).astype(int).values
    nev = np.array([A[i] if i >= 0 else '' for i in ag])
    ismert = (nev != '') & ~np.isin(nev, NEM); magas = np.isin(nev, MAGAS)
    return pd.DataFrame(dict(ev=ev, x=x, y=y, ismert=ismert, magas=magas)), info
def cellak(P, meret=500.0, eltol=0.0):
    P = P.assign(cx=np.floor((P.x - eltol) / meret).astype(int), cy=np.floor((P.y - eltol) / meret).astype(int))
    return P.groupby(['ev', 'cx', 'cy']).agg(n=('x', 'size'), ismert=('ismert', 'sum'), magas=('magas', 'sum')).reset_index()
def rangok(C, kuszob=10):
    C = C.copy(); C['statusz'] = np.where(C.ismert >= kuszob, C.magas / C.ismert.where(C.ismert > 0), np.nan)
    C['suruseg'] = np.where(C.n >= kuszob, C.n.astype(float), np.nan)
    for m in ('statusz', 'suruseg'):
        pct = C.groupby('ev')[m].rank(method='average', pct=True)
        C[m + '_pct'] = pct; C[m + '_o'] = np.ceil(pct * 5).clip(1, 5)
    return C
def atmenetek(C, m, evek=EVEK):
    """cellák mindkét évben ranggal: (t0, t1, cx, cy, o0, o1, p0, p1)"""
    W = C.set_index(['ev', 'cx', 'cy'])
    sor = []
    for a, b in zip(evek[:-1], evek[1:]):
        A_ = W.loc[a][[m + '_o', m + '_pct']].dropna(); B_ = W.loc[b][[m + '_o', m + '_pct']].dropna()
        j = A_.join(B_, lsuffix='0', rsuffix='1', how='inner').reset_index()
        j.columns = ['cx', 'cy', 'o0', 'p0', 'o1', 'p1']; j['t0'] = a; j['t1'] = b; sor.append(j)
    T = pd.concat(sor, ignore_index=True); T[['o0', 'o1']] = T[['o0', 'o1']].astype(int); return T
def matrix(T):
    M = pd.crosstab(T.o0, T.o1).reindex(index=range(1, 6), columns=range(1, 6), fill_value=0); return M
def szomszed_lag(C, m, min_szomszed=2):
    """a kezdőév 8 szomszédos, ranggal bíró cellájának átlagos percentilise, és ennek ötöde évenként"""
    out = []
    for ev, g in C.dropna(subset=[m + '_pct']).groupby('ev'):
        d = {(a, b): p for a, b, p in zip(g.cx, g.cy, g[m + '_pct'])}
        for a, b in d:
            v = [d[(a + i, b + j)] for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and (a + i, b + j) in d]
            out.append((ev, a, b, np.mean(v) if len(v) >= min_szomszed else np.nan, len(v)))
    L = pd.DataFrame(out, columns=['ev', 'cx', 'cy', 'lag', 'nszomszed'])
    L['lag_o'] = np.ceil(L.groupby('ev').lag.rank(method='average', pct=True) * 5).clip(1, 5)
    return L

def atmenetek_kozos(C, m, evek=EVEK):
    """a két kötetben egyaránt ranggal bíró cellák, a rang (percentilis, ötöd) csak ezek között számolva"""
    W = C.set_index(['ev', 'cx', 'cy'])
    sor = []
    for a, b in zip(evek[:-1], evek[1:]):
        A_ = W.loc[a][m].dropna(); B_ = W.loc[b][m].dropna(); k = A_.index.intersection(B_.index)
        j = pd.DataFrame({'v0': A_.loc[k], 'v1': B_.loc[k]}).reset_index()
        for s in ('0', '1'):
            j['p' + s] = j['v' + s].rank(method='average', pct=True); j['o' + s] = np.ceil(j['p' + s] * 5).clip(1, 5).astype(int)
        j['t0'] = a; j['t1'] = b; sor.append(j)
    return pd.concat(sor, ignore_index=True)
def lr_homogeneity(Ms):
    """Rey-féle LR: a szomszédosztályonkénti mátrixok eltérése az összevonttól; Ms: lista 5x5 darabszám-mátrixból"""
    Ms = [np.asarray(M, float) for M in Ms]; P = sum(Ms); Pp = P / np.maximum(P.sum(1, keepdims=True), 1)
    lr = 0.0
    for M in Ms:
        Pk = M / np.maximum(M.sum(1, keepdims=True), 1); msk = M > 0
        lr += 2 * (M[msk] * np.log(Pk[msk] / Pp[msk])).sum()
    return lr

def q_homogeneity(Ms):
    """Pearson-féle χ²: a szomszédosztályonkénti darabszámok eltérése az összevont valószínűségekből várhatótól"""
    Ms = [np.asarray(M, float) for M in Ms]; P = sum(Ms); Pp = P / np.maximum(P.sum(1, keepdims=True), 1); q = 0.0
    for M in Ms:
        E = M.sum(1, keepdims=True) * Pp; msk = E > 0; q += (((M - E) ** 2)[msk] / E[msk]).sum()
    return q

import statsmodels.formula.api as smf
def _cid(d): return pd.factorize(d.cx.astype(str) + '_' + d.cy.astype(str))[0]
def _logit(formula, data):
    for method, kw in (('newton', dict(maxiter=300)), ('bfgs', dict(maxiter=2000)), ('lbfgs', dict(maxiter=5000))):
        f = smf.logit(formula, data=data).fit(disp=0, method=method, cov_type='cluster', cov_kwds={'groups': data.cid}, **kw)
        if f.mle_retvals.get('converged', False): return f, method
    return f, method + ' (nem konvergált)'
def fo_szamok(Cx, m='statusz', evek=EVEK, nperm=999, seed=273):
    """a jelentés fő számai egy cellatáblából: átmenetek, megmaradás, homogenitás, szomszédmodell, terjedés"""
    T = atmenetek_kozos(Cx, m, evek); T['valt'] = np.sign(T.o1 - T.o0)
    o = dict(n=len(T), felso_marad=float(((T.o0 == 5) & (T.o1 == 5)).sum() / max((T.o0 == 5).sum(), 1)), also_marad=float(((T.o0 == 1) & (T.o1 == 1)).sum() / max((T.o0 == 1).sum(), 1)),
             emelkedett=float((T.valt > 0).mean()), csuszott=float((T.valt < 0).mean()),
             spearman={f'{a}-{b}': float(g[['v0', 'v1']].corr('spearman').iloc[0, 1]) for (a, b), g in T.groupby(['t0', 't1'])},
             korszak={f'{a}-{b}': dict(n=int(len(g)), fel=float((g.valt > 0).mean()), marad=float((g.valt == 0).mean()), le=float((g.valt < 0).mean()),
                                        felso_n=int((g.o0 == 5).sum()), felso_marad=float(((g.o0 == 5) & (g.o1 == 5)).sum() / max((g.o0 == 5).sum(), 1))) for (a, b), g in T.groupby(['t0', 't1'])})
    L = szomszed_lag(Cx, m); T = T.merge(L[['ev', 'cx', 'cy', 'lag', 'lag_o']].rename(columns={'ev': 't0'}), on=['t0', 'cx', 'cy'], how='left')
    Tl = T.dropna(subset=['lag_o']).copy(); Tl['lag_o'] = Tl.lag_o.astype(int); Ms = [matrix(Tl[Tl.lag_o == k]).values for k in range(1, 6)]
    lr0, q0 = lr_homogeneity(Ms), q_homogeneity(Ms); rng = np.random.default_rng(seed); PL, PQ = [], []
    for r in range(nperm):
        lo = Tl.groupby('t0').lag_o.transform(lambda s: rng.permutation(s.values)); Mp = [matrix(Tl[lo == k]).values for k in range(1, 6)]
        PL.append(lr_homogeneity(Mp)); PQ.append(q_homogeneity(Mp))
    o.update(n_lag=len(Tl), LR=float(lr0), LR_p=float((1 + (np.array(PL) >= lr0).sum()) / (nperm + 1)), Q=float(q0), Q_p=float((1 + (np.array(PQ) >= q0).sum()) / (nperm + 1)))
    Tl['rel_fel'] = Tl.lag > Tl.p0
    o['rel'] = {('szomszédok feljebb' if k else 'szomszédok lejjebb'): dict(n=int(len(g)), fel=float((g.valt > 0).mean()), le=float((g.valt < 0).mean())) for k, g in Tl.groupby('rel_fel')}
    Tl['cid'] = _cid(Tl); Tl['y_le'] = (Tl.valt < 0).astype(int); Tl['y_fel'] = (Tl.valt > 0).astype(int)
    for y_ in ('y_le', 'y_fel'):
        f, meth = _logit(f'{y_} ~ C(o0) + C(t0) + lag', Tl); ci = np.exp(f.conf_int().loc['lag'])
        o['OR_' + y_] = [float(np.exp(f.params['lag'])), float(ci[0]), float(ci[1]), float(f.pvalues['lag']), meth]
    T['y'] = (T.valt < 0).astype(int); prev = {a: {(x, y): v for x, y, v in zip(g.cx, g.cy, g.y)} for (a, b), g in T.groupby(['t0', 't1'])}
    ev_el = dict(zip(evek[1:], evek[:-1])); sz, sa = [], []
    for t_, x_, y_ in zip(T.t0, T.cx, T.cy):
        p = prev.get(ev_el.get(t_))
        if p is None: sz.append(np.nan); sa.append(np.nan); continue
        v = [p[(x_ + i, y_ + j)] for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and (x_ + i, y_ + j) in p]
        sz.append(np.mean(v) if len(v) >= 2 else np.nan); sa.append(p.get((x_, y_), np.nan))
    T['sz'] = sz; T['sa'] = sa; D2 = T.dropna(subset=['sz', 'sa']).copy(); D2['cid'] = _cid(D2)
    f, meth = _logit('y ~ sz + sa + C(o0) + C(t0)', D2); ci = np.exp(f.conf_int().loc['sz'])
    o['terjedes'] = dict(n=len(D2), cellak=int(D2.cid.nunique()), OR=float(np.exp(f.params['sz'])), also=float(ci[0]), felso=float(ci[1]), p=float(f.pvalues['sz']),
                         OR_sajat=float(np.exp(f.params['sa'])), p_sajat=float(f.pvalues['sa']), modszer=meth)
    return o
def felezes_proba(P, Cx, evek=EVEK, magok=range(2730, 2780), meret=500.0, kuszob_fel=10):
    """kezdőhelyzet a lakók egyik feléből, változás a másikból; OLS, cellánként csoportosítva"""
    P = P[P.ev.isin(evek) & P.ismert].copy(); P['cx'] = np.floor(P.x / meret).astype(int); P['cy'] = np.floor(P.y / meret).astype(int)
    L = szomszed_lag(Cx, 'statusz'); W = Cx.set_index(['ev', 'cx', 'cy']); R = {'d_fuggetlen': [], 'd_naiv': []}; N = []
    for s in magok:
        rng = np.random.default_rng(s); Q = P.assign(fele=rng.integers(0, 2, len(P)))
        G = Q.groupby(['ev', 'cx', 'cy', 'fele']).agg(k=('magas', 'size'), h=('magas', 'sum')).unstack('fele', fill_value=0)
        G.columns = [f'{a}{b}' for a, b in G.columns]; G = G.reset_index()
        G['sA'] = np.where(G.k0 >= kuszob_fel, G.h0 / G.k0.where(G.k0 > 0), np.nan); G['sB'] = np.where(G.k1 >= kuszob_fel, G.h1 / G.k1.where(G.k1 > 0), np.nan)
        Gi = G.set_index(['ev', 'cx', 'cy']); out = []
        for a, b in zip(evek[:-1], evek[1:]):
            A_ = Gi.loc[a][['sA', 'sB']].dropna(); B_ = W.loc[b]['statusz'].dropna(); k = A_.index.intersection(B_.index)
            j = pd.DataFrame({'sA': A_.loc[k, 'sA'], 'sB': A_.loc[k, 'sB'], 'v1': B_.loc[k]}).reset_index()
            for c_ in ('sA', 'sB', 'v1'): j['p_' + c_] = j[c_].rank(method='average', pct=True)
            j['t0'] = a; out.append(j)
        J = pd.concat(out, ignore_index=True).merge(L[['ev', 'cx', 'cy', 'lag']].rename(columns={'ev': 't0'}), on=['t0', 'cx', 'cy']).dropna(subset=['lag'])
        J['cid'] = _cid(J); J['rel'] = J.lag - J.p_sA; J['d_fuggetlen'] = J.p_v1 - J.p_sB; J['d_naiv'] = J.p_v1 - J.p_sA; N.append(len(J))
        for y_ in R:
            f = smf.ols(f'{y_} ~ rel + p_sA + C(t0)', data=J).fit(cov_type='cluster', cov_kwds={'groups': J.cid}); R[y_].append((f.params['rel'], f.pvalues['rel']))
    return {y_: dict(b_median=float(np.median([b for b, _ in v])), b_2_5=float(np.percentile([b for b, _ in v], 2.5)), b_97_5=float(np.percentile([b for b, _ in v], 97.5)),
                     p_median=float(np.median([p for _, p in v])), arany_p05=float(np.mean([p < 0.05 for _, p in v]))) for y_, v in R.items()} | {'n_median': int(np.median(N))}
