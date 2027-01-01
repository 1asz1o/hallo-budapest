
# k271_rem_lib.py (v2: a mintavétel és a kerület-döntetlenek feloldása rendezett sorrendben, így futásról futásra azonos) – kapcsolatképződés a közjegyzői cégjegyzési hálóban, 1920–1944: esetkontroll-minta és gyors feltételes logit
import pickle, json, collections, csv, re, math
import numpy as np, pandas as pd
R = r'C:\Users\ffuk\Downloads\AI_BP_TELEFON'
D = pickle.load(open('.cache/k271_esemenyek_BELSO.pkl', 'rb'))
REC, tie, AKT, PKER, W = D['REC'], D['tie'], D['AKT'], D['PKER'], D['W']
CEG = {r['egyseges_id']: r for r in csv.DictReader(open(R + r'\10_halozat\H001_kj_cegek_egyseges.csv', encoding='utf-8'))}
TIP = [('pénzügy', r'bank|takarék|hitel|biztosít|pénz'), ('közlekedés', r'vasút|hév|közlekedés|hajóz|autó|gépkocsi|automobil|fuvar'),
       ('szövetkezet', r'szövetkezet'), ('ingatlan', r'ingatlan|bérház|házkezel|telek|parcell'), ('ipar', r'gyár|ipar|malom|művek|üzem|textil|vegyi|fém|gép|tégla|szesz|sör|cukor'),
       ('kereskedelem', r'kereskedel|áruház|export|import|nagykeresked'), ('sajtó', r'lap|nyomda|kiadó|hírlap|újság')]
def tip(e):
    n = CEG[e]['egyseges_nev'].lower()
    for t, rx in TIP:
        if re.search(rx, n): return t
    return 'egyéb'
TIPC = {f: tip(f) for f in CEG}
HEV = {f for f, r in CEG.items() if re.search(r'vasút|h\.?é\.?v|helyiérdekű', r['egyseges_nev'].lower())}
c21 = json.load(open(R + r'\08_honlap\hallo-budapest\data\cegek_1921.json', encoding='utf-8'))
CM = {t[8]: (t[0], t[1]) for t in c21['tetelek'] if t[0] is not None and t[1] is not None}
SEAT = {}
for e, r in CEG.items():
    if r['cm1921_kapcsolas'] in ('azonos', 'hasonlo') and r['cm1921_id'] in CM: SEAT[e] = CM[r['cm1921_id']]
_g = json.load(open(R + r'\08_honlap\hallo-budapest\data\cegek_geo.json', encoding='utf-8'))
_n2 = collections.defaultdict(list)
for e, r in CEG.items(): _n2[r['egyseges_nev']].append(e)
for ft in _g['cegek']['features']:
    nv = ft['properties']['nev']; ids = _n2.get(nv, [])
    if len(ids) == 1 and nv.lower() != 'egyéni cég' and ids[0] not in SEAT: SEAT[ids[0]] = tuple(ft['geometry']['coordinates'])
def km(a, b):
    (x1, y1), (x2, y2) = SEAT[a], SEAT[b]
    return math.hypot((x1 - x2) * 111.32 * math.cos(math.radians(47.5)), (y1 - y2) * 110.57)
fpers_y = collections.defaultdict(lambda: collections.defaultdict(set))
for ev, p, f, _ in REC: fpers_y[f][ev].add(p)
FIRST = {f: min(ys) for f, ys in fpers_y.items()}
PK = {p: c.most_common(1)[0][0] for p, c in PKER.items()}
def nszem(f, t): return len(set().union(*[fpers_y[f][y] for y in range(t - W, t + 1) if y in fpers_y[f]]) or set())
def ker_firm(f, t):
    c = collections.Counter(PK[p] for y in sorted(fpers_y[f]) if y <= t - 1 for p in sorted(fpers_y[f][y]) if p in PK)
    return c.most_common(1)[0][0] if c else None
def epit(K_CTRL, seed, kizar=lambda f: False):
    rng = np.random.default_rng(seed)
    adj = collections.defaultdict(set); rows = []; gid = 0
    by_t = collections.defaultdict(list)
    for (a, b), t in tie.items(): by_t[t].append((a, b))
    for t in range(1920, 1945):
        E = [(a, b) for a, b in by_t.get(t, []) if not (kizar(a) or kizar(b))]
        if t >= 1921 and E:
            akt = sorted(f for f in AKT[t] if not kizar(f)); na = len(akt); kc = {}
            def kf(f):
                if f not in kc: kc[f] = ker_firm(f, t)
                return kc[f]
            def sor(a, b, y):
                cp = len(adj[a] & adj[b]); ka, kb = kf(a), kf(b); uj = int(FIRST[a] == t or FIRST[b] == t)
                return dict(g=gid, y=y, ev=t, cp=cp, lcp=math.log1p(cp), vancp=int(cp > 0),
                            ldeg=math.log1p(len(adj[a])) + math.log1p(len(adj[b])),
                            lsize=math.log1p(nszem(a, t)) + math.log1p(nszem(b, t)),
                            azonos_tipus=int(TIPC[a] == TIPC[b] and TIPC[a] != 'egyéb'),
                            uj_ceg=uj, azonos_ker=int(ka is not None and ka == kb), ker_hiany=int((ka is None or kb is None) and not uj),
                            tav_km=(km(a, b) if (a in SEAT and b in SEAT) else np.nan), a=a, b=b)
            for a, b in E:
                rows.append(sor(a, b, 1)); k = 0; tries = 0
                while k < K_CTRL and tries < 50 * K_CTRL:
                    tries += 1; i, j = rng.integers(0, na, 2)
                    if i == j: continue
                    x, y_ = (akt[i], akt[j]) if akt[i] < akt[j] else (akt[j], akt[i])
                    if tie.get((x, y_), 9999) <= t: continue
                    rows.append(sor(x, y_, 0)); k += 1
                gid += 1
        for a, b in by_t.get(t, []): adj[a].add(b); adj[b].add(a)
    df = pd.DataFrame(rows)
    df['korszak'] = pd.cut(df.ev, [1920, 1929, 1937, 1944], labels=['1921–1929', '1930–1937', '1938–1944'])
    return df
def clogit(d, var, iters=60):
    """feltételes logit Newton-módszerrel, csoportonként változó mérettel (maszk); eredmény: béta, se, llf"""
    d = d.sort_values(['g', 'y'], ascending=[True, False])
    gs = d.g.values; X = d[var].values.astype(float); y = d.y.values
    uniq, start, cnt = np.unique(gs, return_index=True, return_counts=True)
    G, M, k = len(uniq), cnt.max(), len(var)
    XX = np.zeros((G, M, k)); MASK = np.zeros((G, M), bool); Y = np.zeros((G, M))
    for gi, (s, c) in enumerate(zip(start, cnt)):
        XX[gi, :c] = X[s:s + c]; MASK[gi, :c] = True; Y[gi, :c] = y[s:s + c]
    b = np.zeros(k)
    def ll_grad_hess(b):
        eta = XX @ b; eta[~MASK] = -np.inf
        mx = eta.max(1, keepdims=True); ex = np.exp(eta - mx); ex[~MASK] = 0
        Z = ex.sum(1, keepdims=True); P = ex / Z
        ll = float(((Y * np.where(MASK, eta, 0)).sum(1) - (np.log(Z[:, 0]) + mx[:, 0])).sum())
        xbar = (P[:, :, None] * XX).sum(1)
        grad = ((Y[:, :, None] * XX).sum(1) - xbar).sum(0)
        dX = XX - xbar[:, None, :]
        H = np.einsum('gm,gmi,gmj->ij', P, dX, dX)
        return ll, grad, H
    ll_old = -np.inf
    for it in range(iters):
        ll, gr, H = ll_grad_hess(b)
        step = np.linalg.solve(H + 1e-9 * np.eye(k), gr)
        t = 1.0
        while True:
            ll_new = ll_grad_hess(b + t * step)[0]
            if ll_new >= ll - 1e-10 or t < 1e-6: break
            t /= 2
        b = b + t * step
        if abs(ll_new - ll) < 1e-8: break
    ll, gr, H = ll_grad_hess(b)
    se = np.sqrt(np.diag(np.linalg.inv(H)))
    return b, se, ll, G
