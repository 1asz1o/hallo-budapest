# 269 – Forró pontok (Getis–Ord Gi*) a háztulajdon mutatóira, a változásokra és a telefonsűrűségre.
# Ugyanaz az eljárás, mint az ipartopográfiai Gi* (03_kod/250/250g_forro_pontok.py):
#   200 m-es EOV-cellák, a cella és 8 szomszédja (bináris, önmagát is tartalmazó Gi*),
#   feltételes permutáció 99 999 húzással (közös permutációs tábla, seed 20261228),
#   kétoldali p = 2·min(p_felső, p_alsó), Benjamini–Hochberg q = 0,05 változónként.
# Cellák: a honlap rácsai (data/racs/haz*_200.json: legalább 5 ingatlan; a változási mutatók legalább 5 kapcsolt házból),
#   telefon: data/racs/idoretegek_200.json (előfizetők cellánként, 1906–1950; a keret az a 3197 cella, ahol bármely évben volt előfizető).
# Használat: python3 k269_forro_pontok_haz_telefon.py <a honlap data mappája> <kimeneti mappa>
import json, os, sys, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Patch
from matplotlib.collections import PatchCollection
from pyproj import Transformer
from shapely.geometry import shape, Point
from shapely.strtree import STRtree
from shapely.ops import transform as stransform

D = sys.argv[1].rstrip('/'); KI = sys.argv[2]; os.makedirs(KI, exist_ok=True)
TR = Transformer.from_crs('EPSG:4326', 'EPSG:23700', always_xy=True)
INV = Transformer.from_crs('EPSG:23700', 'EPSG:4326', always_xy=True)
PERMS = 99999; SEED = 20261228

def kulcs(geom):
    c = np.array(geom['coordinates'][0][:-1]); x, y = TR.transform(c[:, 0].mean(), c[:, 1].mean())
    return int(np.floor(x / 200)), int(np.floor(y / 200))

def bh(p, q=0.05):
    p = np.asarray(p); n = len(p); o = np.argsort(p)
    thr = p[o] <= q * np.arange(1, n + 1) / n
    k = np.max(np.where(thr)[0]) + 1 if thr.any() else 0
    sig = np.zeros(n, bool); sig[o[:k]] = True
    return sig

def gi(keys, y):
    n = len(keys); pos = {k: i for i, k in enumerate(keys)}
    NB = [[pos[(a + dx, b + dy)] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy) and (a + dx, b + dy) in pos] for (a, b) in keys]
    kmax = max(len(x) for x in NB)
    rng = np.random.default_rng(SEED)
    T = np.array([rng.permutation(n - 1)[:kmax] for _ in range(PERMS)])
    p = np.ones(n); hot = np.zeros(n, bool); z = np.zeros(n)
    xb = y.mean(); sd = np.sqrt((y ** 2).mean() - xb ** 2)
    for i in range(n):
        k = len(NB[i]); obs = y[i] + y[NB[i]].sum()
        if k == 0:
            continue   # magányos cella: nem vizsgálható (p = 1)
        idx = T[:, :k].copy(); idx[idx >= i] += 1
        sims = y[i] + y[idx].sum(1)
        ph = ((sims >= obs - 1e-12).sum() + 1) / (PERMS + 1); pl = ((sims <= obs + 1e-12).sum() + 1) / (PERMS + 1)
        p[i] = min(1.0, 2 * min(ph, pl)); hot[i] = ph < pl
        w = k + 1
        z[i] = (obs - w * xb) / (sd * np.sqrt((n * w - w * w) / (n - 1))) if sd > 0 else 0
    return dict(p=p, hot=hot, z=z, sig=bh(p), nnb=np.array([len(x) for x in NB]))

HAZ = {}
for nev in ['haz', 'haz42', 'haz26', 'haz31']:
    rows = []
    for f in json.load(open(f'{D}/racs/{nev}_200.json', encoding='utf-8'))['features']:
        kx, ky = kulcs(f['geometry']); r = dict(f['properties']); r['kx'] = kx; r['ky'] = ky; rows.append(r)
    HAZ[nev] = pd.DataFrame(rows)
it = json.load(open(f'{D}/racs/idoretegek_200.json', encoding='utf-8'))
EVEK = ['1906', '1917', '1929', '1936', '1945', '1946', '1947', '1948', '1949', '1950']
tel = pd.DataFrame([{'kx': int(f['properties']['k'].split(',')[0]), 'ky': int(f['properties']['k'].split(',')[1]),
                     **{e: f['properties']['r'].get(e, {}).get('n', 0) for e in EVEK}} for f in it['cellak']['features']])
telh = HAZ['haz'][['kx', 'ky', 'n']].merge(tel, on=['kx', 'ky'], how='left').fillna(0)
for e in ['1929', '1936']:
    telh[e] = telh[e] / telh['n']

FELADAT = []
for v, l in [('em', 'Átlagos emeletszám'), ('villa', 'Családi ház és villa (%)'), ('ceg', 'Cégtulajdon (%)'), ('kozt', 'Közületi tulajdon (%)'),
             ('uo', 'Helyben lakó tulajdonos (%)'), ('tars', 'Tulajdonostársak (%)'), ('ber', 'Bérjövedelem (medián)')]:
    FELADAT.append(('1933', 'haz', v, l))
for v, l in [('em', 'Emeletszám (medián)'), ('kf', 'Központi fűtés (%)'), ('lift', 'Lift (%)'), ('uj', '1933 után épült ház (%)'),
             ('ceg', 'Cégtulajdon (%)'), ('kozt', 'Közületi tulajdon (%)'), ('uo', 'Helyben lakó tulajdonos (%)'), ('ber', 'Bérjövedelem (medián)')]:
    FELADAT.append(('1942', 'haz42', v, l))
for v, l in [('em', 'Emeletszám (medián)'), ('ceg', 'Cégtulajdon (%)'), ('kozt', 'Közületi tulajdon (%)'), ('ak17', 'Alapbér 1917 (medián, K)'),
             ('b33', 'Bér 1933 / alapbér 1917 (medián)')]:
    FELADAT.append(('1926', 'haz26', v, l))
for v, l in [('ceg', 'Cégtulajdon (%)'), ('kozt', 'Közületi tulajdon (%)'), ('tars', 'Tulajdonostársak (%)')]:
    FELADAT.append(('1931', 'haz31', v, l))
for ds, v, l in [('haz26', 'v26', 'Tulajdonosváltás 1926→1933 (%)'), ('haz31', 'v31', 'Tulajdonosváltás 1931→1933 (%)'),
                 ('haz42', 'valt', 'Tulajdonosváltás 1933→1942 (%)'), ('haz42', 'magan_ceg', 'Magánból cégtulajdonba (%)'),
                 ('haz42', 'magan_kozt', 'Magánból közületi tulajdonba (%)'), ('haz42', 'berv', 'Bérjövedelem 1942/1933 (medián arány)'),
                 ('haz42', 'emv', 'Emeletszám-változás (medián)'), ('haz42', 'i38', 'Váltás 1937 után (az eldönthetők %-a)')]:
    FELADAT.append(('változás', ds, v, l))
for e in EVEK:
    FELADAT.append(('telefon: előfizetők/cella', 'tel', e, f'Előfizetők száma, {e}'))
for e in ['1929', '1936']:
    FELADAT.append(('telefon: előfizető/ingatlan 1933', 'telh', e, f'Előfizetők {e} / ingatlanok 1933'))

EREDM = {}
for cs, ds, v, l in FELADAT:
    df = tel if ds == 'tel' else telh if ds == 'telh' else HAZ[ds]
    d = df[df[v].notna()]
    keys = list(zip(d.kx.astype(int), d.ky.astype(int))); y = d[v].to_numpy(float)
    EREDM[(cs, ds, v)] = {'leiras': l, 'keys': keys, 'y': y, **gi(keys, y)}
    print(cs, l, 'kész', flush=True)

# összesítő, kerületek az 1936-os határok szerint (a cella középpontja)
kerf = json.load(open(f'{D}/keruletek_1936.json', encoding='utf-8'))['features']
KP = [shape(f['geometry']) for f in kerf]; KN = [f['properties']['kerulet'] for f in kerf]; tree = STRtree(KP); _kc = {}
def ker(k):
    if k not in _kc:
        lon, lat = INV.transform((k[0] + 0.5) * 200, (k[1] + 0.5) * 200); pt = Point(lon, lat)
        hit = [i for i in tree.query(pt) if KP[i].contains(pt)]; _kc[k] = KN[hit[0]] if hit else 'kívül'
    return _kc[k]
ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XIV', 'kívül']
def kerlista(keys):
    c = pd.Series([ker(tuple(k)) for k in keys]).value_counts()
    return ', '.join(f'{r} {c[r]}' for r in ROM if r in c.index)
sor = []
for (cs, ds, v), r in EREDM.items():
    keys = r['keys']; y = r['y']; sig = r['sig']; hot = r['hot']; p = r['p']; H = sig & hot; C = sig & ~hot
    sor.append({'csoport': cs, 'valtozo': r['leiras'], 'kulcs': f'{ds}.{v}', 'cellak': len(y), 'szomszed_nelkul': int((r['nnb'] == 0).sum()),
                'forro': int(H.sum()), 'forro_p001': int((H & (p <= 0.001)).sum()), 'hideg': int(C.sum()),
                'median_osszes': round(float(np.median(y)), 4), 'median_forro': round(float(np.median(y[H])), 4) if H.any() else None,
                'median_hideg': round(float(np.median(y[C])), 4) if C.any() else None,
                'forro_keruletek_1936': kerlista([k for k, h in zip(keys, H) if h]), 'hideg_keruletek_1936': kerlista([k for k, c in zip(keys, C) if c])})
pd.DataFrame(sor).to_csv(f'{KI}/269_forro_pontok_osszesites.csv', index=False, encoding='utf-8')

# áttekintő térkép (hat panel)
FWD = TR.transform
ker_eov = [stransform(FWD, g) for g in KP]
duna = stransform(FWD, shape(json.load(open(f'{D}/duna.json', encoding='utf-8'))['features'][0]['geometry']))
PANELS = [(('1933', 'haz', 'ber'), 'Bérjövedelem (medián), 1933'), (('1933', 'haz', 'villa'), 'Családi ház és villa (%), 1933'),
          (('1942', 'haz42', 'lift'), 'Lift (%), 1942'), (('változás', 'haz42', 'valt'), 'Tulajdonosváltás 1933 → 1942 (%)'),
          (('telefon: előfizetők/cella', 'tel', '1936'), 'Előfizetők cellánként, 1936'),
          (('telefon: előfizető/ingatlan 1933', 'telh', '1936'), 'Előfizetők 1936 / ingatlanok 1933')]
C_FF, C_F, C_H, C_N = '#a50f15', '#ef6548', '#2c7fb8', '#d9d9d9'
allk = np.array([k for key, _ in PANELS for k in EREDM[key]['keys']])
X0, X1 = allk[:, 0].min() * 200 - 400, (allk[:, 0].max() + 1) * 200 + 400
Y0, Y1 = allk[:, 1].min() * 200 - 400, (allk[:, 1].max() + 1) * 200 + 400
def geoms(g): return g.geoms if g.geom_type == 'MultiPolygon' else [g]
plt.rcParams.update({'font.size': 11, 'axes.titlesize': 11, 'legend.fontsize': 10, 'axes.titlelocation': 'left', 'savefig.dpi': 400, 'savefig.bbox': 'tight'})
fig, axs = plt.subplots(2, 3, figsize=(10, 7.8), layout='constrained')
for ax, (key, cim) in zip(axs.flat, PANELS):
    r = EREDM[key]; sig = r['sig']; hot = r['hot']; p = r['p']
    for pg in geoms(duna): x, y = pg.exterior.xy; ax.fill(x, y, color='#dbe9f6', lw=0, zorder=0)
    grey, ff, f, cold = [], [], [], []
    for (kx, ky), s, h, pv in zip(r['keys'], sig, hot, p):
        rect = Rectangle((kx * 200, ky * 200), 200, 200)
        (ff if (s and h and pv <= 0.001) else f if (s and h) else cold if s else grey).append(rect)
    ax.add_collection(PatchCollection(grey, facecolor=C_N, edgecolor='none', zorder=1))
    ax.add_collection(PatchCollection(f, facecolor=C_F, edgecolor='none', zorder=2))
    ax.add_collection(PatchCollection(ff, facecolor=C_FF, edgecolor='none', zorder=3))
    ax.add_collection(PatchCollection(cold, facecolor='white', edgecolor=C_H, linewidth=0.9, zorder=3))
    for g in ker_eov:
        for pg in geoms(g): x, y = pg.exterior.xy; ax.plot(x, y, color='#6B6B6B', lw=0.4, zorder=4)
    ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    for s_ in ax.spines.values(): s_.set_visible(False)
    ax.set_title(f'{cim}\n{int((sig & hot).sum())} forró, {int((sig & ~hot).sum())} hideg / {len(sig)} cella')
axs[1, 0].plot([X0 + 600, X0 + 2600], [Y0 + 600] * 2, color='black', lw=2); axs[1, 0].text(X0 + 1600, Y0 + 900, '2 km', ha='center', va='bottom')
fig.legend(handles=[Patch(facecolor=C_FF, label='forró pont, p ≤ 0,001'), Patch(facecolor=C_F, label='forró pont (hamis felfedezés ≤ 5%)'),
                    Patch(facecolor='white', edgecolor=C_H, linewidth=0.9, label='hideg pont'), Patch(facecolor=C_N, label='nem tér el a véletlentől')],
           loc='outside lower center', ncols=4, frameon=False)
fig.savefig(f'{KI}/269_forro_pontok_attekintes.png'); plt.close(fig)
