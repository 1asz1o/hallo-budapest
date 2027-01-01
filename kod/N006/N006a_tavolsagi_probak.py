# N006a – a honlapon közölt távolsági állítások (H003, 7. pont) ellenőrzése szigorúbb nullmodellekkel
# A H003 kódját változatlanul futtatja a 6. pontig (háló, lokalizálás), majd négy próbát ismétel:
#   A) eredeti: véletlen párosítás a teljes készletből, légvonal (reprodukció)
#   B) kerületen belüli csere: a pár második tagja a megfigyelt partnerrel azonos kerületből (a városszerkezet kiszűrése)
#   C) „hídtávolság”: a Duna két partja közötti pároknál a távolság a korabeli közúti hidakon át (1925–1935: Margit, Lánchíd, Erzsébet, Ferenc József)
#   D) cégenkénti összesítés: egy cég = egy megfigyelés (a cégjegyzők nem függetlenek), cégszintű permutáció
#   + MRQAP a cég–cég összefonódásra (közös cégjegyző) a távolsággal, a kerületazonossággal és a cégtípus-azonossággal
import sys, json, math, re, collections, itertools
import numpy as np
from shapely.geometry import shape, LineString, Point
from scipy.spatial import cKDTree
IN, OUT = '/home/claude/N006/in/', '/home/claude/N006/out/'
src = open('/mnt/user-data/uploads/AI_BP_TELEFON/03_kod/H003/H003_halozat_ujraepites.py', encoding='utf-8').read()
src = src.split('# ---------- 7) georeferált háló')[0]
sys.argv = ['H003', IN, OUT]
G = {}; exec(src, G)
FL, PL, HZ, FF, pf, fh, ph, own, CEG = (G[k] for k in ['FL', 'PL', 'HZ', 'FF', 'pf', 'fh', 'ph', 'own', 'CEG'])
ST = dict(alap=dict(ceg_lokalizalt=len(FL), szemely_lokalizalt=len(PL)))
rng = np.random.default_rng(6)

def km(a, b): return math.hypot((a[0] - b[0]) * 111.32, (a[1] - b[1]) * 111.32 * math.cos(math.radians(47.5)))
# Duna-part: a vízfelület fő mederszakaszának közepe az adott szélességen
DUNA = shape(json.load(open('/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/duna.json'))['features'][0]['geometry'])
_cache = {}
def kozep(lat):
    k = round(lat, 3)
    if k not in _cache:
        inter = DUNA.intersection(LineString([(18.85, k), (19.30, k)]))
        segs = [inter] if inter.geom_type == 'LineString' else list(getattr(inter, 'geoms', []))
        segs = [s for s in segs if s.length > 0]
        _cache[k] = None if not segs else np.mean(max(segs, key=lambda s: s.length).xy[0])
    return _cache[k]
def oldal(p):
    c = kozep(p[0]); return None if c is None else ('B' if p[1] < c else 'P')
HIDAK = [(47.5148, 19.0478), (47.4988, 19.0437), (47.4908, 19.0487), (47.4859, 19.0553)]
def hkm(a, b):
    oa, ob = oldal(a), oldal(b)
    if oa and ob and oa != ob: return min(km(a, h) + km(h, b) for h in HIDAK)
    return km(a, b)

# kerület: a legközelebbi 1933-as ház kerülete (régi, tízkerületes beosztás)
hk = [(x['lat'], x['lon'], x['ker']) for x in HZ.values()]
tree = cKDTree(np.c_[[h[0] for h in hk], [h[1] * math.cos(math.radians(47.5)) for h in hk]])
def ker(p): return hk[tree.query([p[0], p[1] * math.cos(math.radians(47.5))])[1]][2]

HL = {h: (x['lat'], x['lon']) for h, x in HZ.items()}
cegH = {h: HL[h] for h, x in HZ.items() if x['tip'] == 'ceg'}
mag = sorted(h for h, x in HZ.items() if x['tip'] not in ('ceg', 'kozuleti', 'egyhazi'))
maganH = {h: HL[h] for h in rng.choice(mag, 5000, replace=False)}
P_ff = sorted({(a, b) for a, b in FF.edges() if a in FL and b in FL and FL[a] != FL[b]})
P_pf = [(p, f) for p, fs in pf.items() if p in PL for f in fs if f in FL]
P_fh = [(f, h) for f, hs in fh.items() if f in FL for h in hs]
pkc = collections.Counter(p[2:].split('|')[0] for p in pf)
P_ph = [(p, own[p[2:].split('|')[0]][0]) for p in pf if p in PL and pkc[p[2:].split('|')[0]] == 1 and len(own.get(p[2:].split('|')[0], [])) == 1 and not ph.get(p)]
# P_pf: (személy, cég) – a cég a "pár második tagja"; a próbák mindenhol a második tagot cserélik, ahogy a H003
PROB = {'ceg_ceg': (P_ff, FL, FL, FL), 'cegjegyzo_ceg': (P_pf, PL, FL, FL), 'ceg_haz': (P_fh, FL, HL, cegH), 'cegjegyzo_sajat_haz': (P_ph, PL, HL, maganH)}
N = 2000
for name, (pairs, pa, pb, pool) in PROB.items():
    keys = list(pool); P = np.array([pool[k] for k in keys]); pker = np.array([ker(pool[k]) for k in keys])
    byk = {k: np.where(pker == k)[0] for k in set(pker)}
    r = dict(n=len(pairs))
    for dname, dist in [('legvonal', km), ('hidtav', hkm)]:
        obs = np.array([dist(pa[a], pb[b]) for a, b in pairs]); med_o = float(np.median(obs))
        # A) teljes készlet
        medA = []
        for _ in range(N if dname == 'legvonal' else 500):
            idx = rng.integers(0, len(P), len(pairs)); medA.append(np.median([dist(pa[a], tuple(P[j])) for (a, _), j in zip(pairs, idx)]))
        # B) a partner kerületén belül
        kb = [ker(pb[b]) for _, b in pairs]; medB = []
        for _ in range(N if dname == 'legvonal' else 500):
            d = [dist(pa[a], tuple(P[rng.choice(byk[k])])) if k in byk and len(byk[k]) else dist(pa[a], pb[b]) for (a, b), k in zip(pairs, kb)]
            medB.append(np.median(d))
        medA, medB = np.array(medA), np.array(medB)
        r[dname] = dict(median_km=round(med_o, 2), A_vart=round(float(medA.mean()), 2), A_p=round(float((medA <= med_o).mean()), 4),
                        B_kerueleten_belul_vart=round(float(medB.mean()), 2), B_p=round(float((medB <= med_o).mean()), 4),
                        azonos_keruletben=round(float(np.mean([ker(pa[a]) == k for (a, _), k in zip(pairs, kb)])), 3))
    # D) cégenkénti összesítés (cégjegyző–cég: a cég, cég–ház: a cég, cég–cég: az első cég)
    grp = collections.defaultdict(list)
    for a, b in pairs: grp[b if name == 'cegjegyzo_ceg' else a].append((a, b))
    gl = list(grp.values())
    def stat(fn):
        return float(np.median([np.median([fn(a, b) for a, b in g]) for g in gl]))
    obsD = stat(lambda a, b: km(pa[a], pb[b]))
    simD = []
    for _ in range(1000):
        # cégszintű csere: egy csoport minden párja ugyanazt a véletlen második tagot kapja (a függőség megtartásával)
        meds = []
        for g in gl:
            if name == 'cegjegyzo_ceg':
                j = tuple(P[rng.integers(0, len(P))]); meds.append(np.median([km(pa[a], j) for a, _ in g]))
            else:
                meds.append(np.median([km(pa[a], tuple(P[rng.integers(0, len(P))])) for a, _ in g]))
        simD.append(np.median(meds))
    simD = np.array(simD)
    r['D_cegszint'] = dict(csoport=len(gl), median_km=round(obsD, 2), vart=round(float(simD.mean()), 2), p=round(float((simD <= obsD).mean()), 4))
    ST[name] = r; print(name, json.dumps(r, ensure_ascii=False))

# ---------- MRQAP: közös cégjegyző ~ távolság + azonos kerület + azonos cégtípus ----------
TIP = [('penzugy', r'bank|takarék|hitel|biztosít|pénz'), ('kozlekedes', r'vasút|hév|közlekedés|hajóz|autó|gépkocsi|automobil'),
       ('szovetkezet', r'szövetkezet'), ('ingatlan', r'ingatlan|bérház|házkezel|telek|építő'), ('ipar', r'gyár|ipar|malom|művek|üzem|textil|vegyi|fém|gép|tégla')]
def tip(e):
    n = CEG[e]['egyseges_nev'].lower()
    for t, rx in TIP:
        if re.search(rx, n): return t
    return 'egyeb'
nodes = sorted(FL); n = len(nodes); ix = {e: i for i, e in enumerate(nodes)}
Y = np.zeros((n, n))
for a, b in FF.edges():
    if a in ix and b in ix: Y[ix[a], ix[b]] = Y[ix[b], ix[a]] = 1
D = np.array([[km(FL[a], FL[b]) for b in nodes] for a in nodes]); LD = np.log1p(D)
K = np.array([ker(FL[e]) for e in nodes]); SK = (K[:, None] == K[None, :]).astype(float)
TT = np.array([tip(e) for e in nodes]); STP = ((TT[:, None] == TT[None, :]) & (TT[:, None] != 'egyeb')).astype(float)
iu = np.triu_indices(n, 1)
def ols(y, Xs):
    X = np.c_[np.ones(len(y)), np.column_stack(Xs)]; b, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ b; s2 = res @ res / (len(y) - X.shape[1]); se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return b, b / se
Xm = [LD[iu], SK[iu], STP[iu]]
b0, t0 = ols(Y[iu], Xm)
# Dekker-féle „double semi-partialling”: minden változóra a többi változóra regresszált maradékmátrixot permutáljuk
tsim = np.zeros((1000, 3))
for k in range(3):
    others = [Xm[j] for j in range(3) if j != k]
    Xo = np.c_[np.ones(len(iu[0])), np.column_stack(others)]
    bo, *_ = np.linalg.lstsq(Xo, Xm[k], rcond=None); E = np.zeros((n, n)); E[iu] = Xm[k] - Xo @ bo; E = E + E.T
    for s in range(1000):
        p = rng.permutation(n); Ep = E[np.ix_(p, p)]
        _, t = ols(Y[iu], [Ep[iu]] + others); tsim[s, k] = t[1]
pv = [float((np.abs(tsim[:, k]) >= abs(t0[k + 1])).mean()) for k in range(3)]
ST['mrqap'] = dict(ceg=n, el=int(Y[iu].sum()), parok=len(iu[0]), suruseg=round(float(Y[iu].mean()), 5),
                   valtozok=['log(1+km)', 'azonos kerület', 'azonos cégtípus'], b=[round(float(x), 6) for x in b0[1:]], t=[round(float(x), 2) for x in t0[1:]], p_qap=pv,
                   tipusok=dict(collections.Counter(TT)))
# kontrollként: azonos típusú cégpárok közti élek aránya
ST['mrqap']['el_arany_azonos_tipus'] = round(float(Y[iu][STP[iu] == 1].mean()), 4); ST['mrqap']['el_arany_kulonbozo'] = round(float(Y[iu][STP[iu] == 0].mean()), 4)
ST['mrqap']['el_arany_azonos_kerulet'] = round(float(Y[iu][SK[iu] == 1].mean()), 4); ST['mrqap']['el_arany_mas_kerulet'] = round(float(Y[iu][SK[iu] == 0].mean()), 4)
print(json.dumps(ST['mrqap'], ensure_ascii=False))
json.dump(ST, open(OUT + 'N006_stat.json', 'w'), ensure_ascii=False, indent=1)
