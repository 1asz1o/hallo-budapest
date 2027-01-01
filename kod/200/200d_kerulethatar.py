# 200d – kerülethatár-teszt: azonos távolságú szomszéd utcaszakaszok profil-hasonlósága azonos vs eltérő kerületben,
# négy kerületbeosztással (forrás szerinti; régi 10 kerület – 1929; új 14 – 1947; Nagy-Budapest 22 – 1950)
import pickle, numpy as np, collections, json
from scipy.spatial import cKDTree
T = pickle.load(open('tetelek.pkl', 'rb'))
REF = {}
for nev, ev in [('regi10', 1929), ('uj14', 1947), ('nb22', 1950)]:
    P = [(d['x'], d['y'], d['k']) for d in T[ev] if d['k']]
    REF[nev] = (cKDTree(np.array([(p[0], p[1]) for p in P])), [p[2] for p in P])
def cimke(L, sema):
    if sema == 'forras': return [d['k'] or None for d in L]
    tr, lab = REF[sema]; _, ix = tr.query(np.array([(d['x'], d['y']) for d in L])); return [lab[i] for i in ix]
MIN = 15; BINS = [0, 150, 300, 450, 600]
rng = np.random.default_rng(11)
def egysegek(ev, sema):
    L = [d for d in T[ev] if 0 <= d['a'] < 19]; lab = cimke(L, sema)
    g = collections.defaultdict(list)
    for d, k in zip(L, lab):
        if k: g[(d['u'], k)].append(d)
    U = []
    for (u, k), P in g.items():
        if len(P) < MIN: continue
        c = np.bincount([p['a'] for p in P], minlength=19)
        U.append((u, k, np.mean([p['x'] for p in P]), np.mean([p['y'] for p in P]), np.sqrt(c / c.sum())))
    return U
def hatas(U, idx=None):
    if idx is None: idx = np.arange(len(U))
    V = [U[i] for i in idx]; C = np.array([(v[2], v[3]) for v in V]); H = np.array([v[4] for v in V])
    pr = cKDTree(C).query_pairs(BINS[-1], output_type='ndarray')
    pr = pr[[V[a][0] != V[b][0] for a, b in pr]]           # azonos utca két szakasza külön
    if len(pr) == 0: return None
    d = np.linalg.norm(C[pr[:, 0]] - C[pr[:, 1]], axis=1); sim = 1 - np.sqrt(0.5 * ((H[pr[:, 0]] - H[pr[:, 1]]) ** 2).sum(1))
    same = np.array([V[a][1] == V[b][1] for a, b in pr]); b = np.digitize(d, BINS) - 1
    diffs, ws = [], []
    for j in range(len(BINS) - 1):
        m = b == j
        if (m & same).sum() >= 5 and (m & ~same).sum() >= 5:
            diffs.append(sim[m & same].mean() - sim[m & ~same].mean()); ws.append(m.sum())
    return float(np.average(diffs, weights=ws)) if ws else None, int(len(pr)), int((~same).sum())
def utca_ket_oldala(U):
    """ugyanazon utca két kerületbe eső szakasza: hasonlóság vs az egyes szakaszok saját kerületi, 600 m-en belüli szomszédai"""
    C = np.array([(v[2], v[3]) for v in U]); H = np.array([v[4] for v in U]); tr = cKDTree(C)
    by = collections.defaultdict(list)
    for i, v in enumerate(U): by[v[0]].append(i)
    s_kozte, s_sajat = [], []
    for u, ix in by.items():
        for a in ix:
            for b in ix:
                if a < b and U[a][1] != U[b][1] and np.linalg.norm(C[a] - C[b]) < 1500:
                    s_kozte.append(1 - np.sqrt(0.5 * ((H[a] - H[b]) ** 2).sum()))
                    for z in (a, b):
                        nb = [j for j in tr.query_ball_point(C[z], 600) if U[j][1] == U[z][1] and U[j][0] != u]
                        if nb: s_sajat.append(np.mean([1 - np.sqrt(0.5 * ((H[z] - H[j]) ** 2).sum()) for j in nb]))
    return (round(float(np.mean(s_kozte)), 3) if s_kozte else None, len(s_kozte), round(float(np.mean(s_sajat)), 3) if s_sajat else None)
OUT = {}
for ev in sorted(T):
    OUT[ev] = {}
    for sema in ['forras', 'regi10', 'uj14', 'nb22']:
        U = egysegek(ev, sema); h = hatas(U)
        if not h or h[0] is None: continue
        bs = [hatas(U, rng.integers(0, len(U), len(U))) for _ in range(150)]
        bs = [x[0] for x in bs if x and x[0] is not None]
        OUT[ev][sema] = dict(hatas=round(h[0], 4), ci=[round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)], par=h[1], hatarpar=h[2], egyseg=len(U), ket_oldal=utca_ket_oldala(U))
        print(ev, sema, OUT[ev][sema])
json.dump(OUT, open('200d_kerulethatar.json', 'w'), indent=1)
