# 200g – ipar és közlekedési csomópontok: logisztikus modell ágazatonként és évenként, blokkolt bootstrap
import json, pickle, numpy as np, collections, warnings
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform as stf
from scipy.spatial import cKDTree
import statsmodels.api as sm
warnings.filterwarnings('ignore')
T = pickle.load(open('tetelek.pkl', 'rb'))
F = Transformer.from_crs(4326, 23700, always_xy=True).transform
H = json.load(open('200f_csomopontok.json'))
for h in H: h['x'], h['y'] = F(h['lon'], h['lat'])
DUNA = stf(F, shape(json.load(open('/home/claude/work/site/data/duna.json'))['features'][0]['geometry'])).boundary
dx, dy = F(19.0549, 47.4979)
# a Duna-part sűrű pontokkal (gyors távolsághoz)
pts = np.array([DUNA.interpolate(t).coords[0] for t in np.arange(0, DUNA.length, 25)]); DT = cKDTree(pts)
CSOP = {'Gép-, vas-, fémipar': [1], 'Építőipar, építőanyag': [7], 'Vegyipar': [8], 'Fa- és bútoripar': [10], 'Közlekedés, szállítás': [11],
        'Nyersanyag, energia, mezőgazd.': [17], 'Élelmiszer': [5], 'Nagy- és vegyes kereskedelem': [15], 'Textil, ruházat': [2], 'Pénzügy, jog, irodák': [0, 4, 6]}
NAGY = {k: v for k, v in CSOP.items()}
UJ_KER = {'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX', 'XXI', 'XXII'}
rng = np.random.default_rng(200)
OUT = {}
for ev in sorted(T):
    L = [d for d in T[ev] if 0 <= d['a'] < 19 and d['k'] not in UJ_KER]
    X = np.array([(d['x'], d['y']) for d in L]); A = np.array([d['a'] for d in L])
    def mind(grp):
        hh = [h for h in H if h['csoport'] == grp and (h['csoport'] != 'kikoto' or h['kezdet'] <= ev)]
        return cKDTree(np.array([(h['x'], h['y']) for h in hh])).query(X)[0]
    dt, ds, dk = mind('teher'), mind('szemely'), mind('kikoto')
    dc = np.hypot(X[:, 0] - dx, X[:, 1] - dy); dd = DT.query(X)[0]
    lg = lambda v: np.log2(np.maximum(v, 100))
    Z = np.column_stack([lg(dt), lg(ds), lg(dk), lg(dc), lg(dd)]); Z = sm.add_constant(Z)
    cell = (X[:, 0] // 500).astype(int) * 100000 + (X[:, 1] // 500).astype(int); cells = np.unique(cell); cix = {c: np.where(cell == c)[0] for c in cells}
    OUT[ev] = {'n': len(L)}
    for nev, ag in CSOP.items():
        y = np.isin(A, ag).astype(int)
        if y.sum() < 40: continue
        try: b = sm.Logit(y, Z).fit(disp=0).params
        except Exception: continue
        bs = []
        for r in range(80):
            ix = np.concatenate([cix[c] for c in rng.choice(cells, len(cells))])
            try: bs.append(sm.Logit(y[ix], Z[ix]).fit(disp=0, maxiter=60).params)
            except Exception: pass
        bs = np.array(bs)
        # esélyhányados a távolság felezésére: exp(-β)
        def orr(j): return [round(float(np.exp(-b[j])), 2), round(float(np.exp(-np.percentile(bs[:, j], 97.5))), 2), round(float(np.exp(-np.percentile(bs[:, j], 2.5))), 2)]
        # leíró: arány a teher-csomóponttól 1 km-en belül vs távolabb, csak a belvárostól 2,5 km-nél távolabbi tételekben
        m = dc > 2500
        near, far = m & (dt < 1000), m & (dt >= 1000)
        OUT[ev][nev] = dict(db=int(y.sum()), teher=orr(1), szemely=orr(2), kikoto=orr(3), kozpont=orr(4), duna=orr(5),
                           arany_kozel=round(float(y[near].mean()), 3) if near.sum() > 30 else None, arany_tavol=round(float(y[far].mean()), 3) if far.sum() > 30 else None)
        print(ev, f'{nev:32s}', OUT[ev][nev]['db'], 'teher', OUT[ev][nev]['teher'], 'szemely', OUT[ev][nev]['szemely'], 'kikötő', OUT[ev][nev]['kikoto'], 'Duna', OUT[ev][nev]['duna'])
json.dump(OUT, open('200g_ipar_kozlekedes.json', 'w'), ensure_ascii=False, indent=1)
