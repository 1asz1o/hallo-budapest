# 200k – ábrák a 4. ponthoz: utcagradiensek, típusstabilitás, kerülethatár, ipar–közlekedés
import json, pickle, collections, math, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, LineCollection
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from matplotlib import font_manager
from scipy.cluster.hierarchy import linkage, fcluster, dendrogram
from pyproj import Transformer
for f in font_manager.findSystemFonts():
    if 'Inter' in f: font_manager.fontManager.addfont(f)
plt.rcParams.update({'font.family': 'Inter', 'font.size': 9, 'axes.edgecolor': '#999', 'axes.labelcolor': '#333', 'xtick.color': '#555', 'ytick.color': '#555'})
SITE = '/home/claude/work/site/'; IMG = SITE + 'img/'
DIV = ['#2c6aa0', '#7fb0d6', '#cfe1ee', '#e6e6e6', '#f6d0a8', '#e8935a', '#b8501f']
KER = json.load(open(SITE + 'data/keruletek_1936.json')); DUNA = json.load(open(SITE + 'data/duna.json'))
EXT = (18.97, 19.19, 47.42, 47.58)
FORR = 'Forrás: budapesti telefonkönyvek; Ferenczi L., Halló, Budapest!'
def poly(g): return [g['coordinates'][0]] if g['type'] == 'Polygon' else [p[0] for p in g['coordinates']]
def alap(ax, ker=True):
    for f in DUNA['features']:
        for p in poly(f['geometry']): ax.add_collection(PolyCollection([p], facecolor='#cfe0ea', edgecolor='none', zorder=0))
    if ker:
        for f in KER['features']:
            for p in poly(f['geometry']): ax.add_collection(PolyCollection([p], facecolor='none', edgecolor='#8a8a8a', linewidth=0.35, zorder=3))
    ax.set_xlim(EXT[0], EXT[1]); ax.set_ylim(EXT[2], EXT[3]); ax.set_aspect(1 / 0.6755); ax.axis('off')
def lab(v, lep):
    for i, t in enumerate(lep):
        if v < t: return i
    return len(lep)
# ---------- 1. utcagradiensek ----------
C = pickle.load(open('200c_pca.pkl', 'rb')); rows = C['rows']
GEOM = {f['properties']['utca']: f['geometry'] for f in json.load(open(SITE + 'data/utca_jelleg.json'))['features']}
def segs(g): return g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
EVS = [1917, 1929, 1947, 1950]
fig, axs = plt.subplots(2, 4, figsize=(12.4, 8.0))
TEN = [(0, 'Irodai–hivatali (kék) ↔ ruházati–kereskedelmi (narancs) utcák'), (1, 'Belvárosi üzleti mag (kék) ↔ lakónegyedi termelő és ellátó utcák (narancs)')]
LEP = {}
for i, _ in TEN:
    v = np.array([r['pc'][i] for r in rows]); q = np.quantile(np.abs(v), [0.25, 0.5, 0.8]); LEP[i] = [-q[2], -q[1], -q[0], q[0], q[1], q[2]]
nincs = 0
for row, (i, cim) in enumerate(TEN):
    for col, ev in enumerate(EVS):
        ax = axs[row, col]; alap(ax)
        L, cc = [], []
        for r in rows:
            if r['ev'] != ev: continue
            g = GEOM.get(r['u'])
            if not g: nincs += 1; continue
            for s in segs(g): L.append(s); cc.append(DIV[lab(r['pc'][i], LEP[i])])
        ax.add_collection(LineCollection(L, colors=cc, linewidths=1.6, zorder=4, capstyle='round'))
        ax.set_title(f'{ev}', fontsize=10, fontweight='bold')
        if col == 0: ax.text(-0.02, 0.5, f'{row + 1}. tengely', transform=ax.transAxes, rotation=90, va='center', ha='right', fontsize=9.5, fontweight='bold')
    TCIM = cim
    fig.text(0.5, 0.915 - row * 0.447, f'{row + 1}. tengely: ' + cim, ha='center', fontsize=9.5, color='#222', fontweight='medium')
fig.suptitle('Az utcák ágazati jellegének két fő tengelye, 1917–1950', fontsize=11.5, fontweight='bold', y=0.985)
fig.text(0.5, 0.95, FORR + ' Utcák legalább 20 üzleti tétellel; a színek az összes év közös skáláján. Kerülethatár: 1936.', ha='center', fontsize=7, color='#666')
h = [Patch(color=DIV[0], label='erősen −'), Patch(color=DIV[1], label='−'), Patch(color=DIV[2], label='enyhén −'), Patch(color=DIV[3], label='semleges'),
     Patch(color=DIV[4], label='enyhén +'), Patch(color=DIV[5], label='+'), Patch(color=DIV[6], label='erősen +')]
fig.legend(handles=h, loc='lower center', ncol=7, frameon=False, fontsize=8, title='főkomponens-pontszám (a határok az abszolút értékek 25., 50. és 80. percentilisénél)', title_fontsize=8)
plt.subplots_adjust(left=0.03, right=0.995, top=0.875, bottom=0.08, wspace=0.02, hspace=0.26)
fig.savefig(IMG + '200_abra1_utcak_tengelyei.png', dpi=170); fig.savefig(IMG + '200_abra1_utcak_tengelyei.pdf'); plt.close(fig)
print('utca geometria nélkül:', nincs)
# ---------- 2. típusok stabilitása: dendrogram (700 m-es hatszög) + Jaccard ----------
T = pickle.load(open('tetelek.pkl', 'rb'))
MAKRO = [[0, 4, 6], [2, 14, 15, 16], [1, 7, 8, 10, 12, 18], [5, 9], [3], [11, 17], [13]]
NEV7 = ['Pénzügy, jog, irodák', 'Kereskedelem, ruházat', 'Ipar', 'Élelmiszer, vendéglátás', 'Egészségügy', 'Közlekedés, nyersanyag', 'Oktatás, kultúra']
M = np.zeros((19, 7))
for i, g in enumerate(MAKRO): M[g, i] = 1
S = 400
def hexid(x, y):
    q = (math.sqrt(3) / 3 * x - y / 3) / S; r = (2 / 3 * y) / S; xx, zz = q, r; yy = -xx - zz; rx, ry, rz = round(xx), round(yy), round(zz)
    dx, dy, dz = abs(rx - xx), abs(ry - yy), abs(rz - zz)
    if dx > dy and dx > dz: rx = -ry - rz
    elif dy > dz: ry = -rx - rz
    else: rz = -rx - ry
    return (rx, rz)
def hexpoly(h):
    q, r = h; cx = S * math.sqrt(3) * (q + r / 2); cy = S * 1.5 * r
    return [(cx + S * math.cos(math.radians(60 * k + 30)), cy + S * math.sin(math.radians(60 * k + 30))) for k in range(6)]
cells = collections.defaultdict(lambda: np.zeros(19))
for ev, Lx in T.items():
    for d in Lx:
        if 0 <= d['a'] < 19: cells[(ev, hexid(d['x'], d['y']))][d['a']] += 1
keys = [k for k, c in cells.items() if c.sum() >= 80]; C0 = np.array([cells[k] @ M for k in keys]); X = np.sqrt(C0 / C0.sum(1, keepdims=True))
Z = linkage(X, 'ward'); K = 5; labh = fcluster(Z, K, 'maxclust')
rng = np.random.default_rng(3); jac = collections.defaultdict(list)
for b in range(60):
    cb = np.array([rng.multinomial(int(c.sum()), c / c.sum()) for c in C0]); lb = fcluster(linkage(np.sqrt(cb / cb.sum(1, keepdims=True)), 'ward'), K, 'maxclust')
    for t in range(1, K + 1):
        A = set(np.where(labh == t)[0]); jac[t].append(max(len(A & set(np.where(lb == s)[0])) / len(A | set(np.where(lb == s)[0])) for s in range(1, K + 1)))
JH = {t: float(np.mean(jac[t])) for t in range(1, K + 1)}
base = C0.sum(0) / C0.sum(); TIPN = {}
for t in range(1, K + 1):
    p = C0[labh == t].sum(0) / C0[labh == t].sum(); lq = p / base; top = np.argsort(-lq)[:2]
    TIPN[t] = ' + '.join(NEV7[j].split(',')[0].lower() for j in top)
print('hex típusok:', {t: (int((labh == t).sum()), round(JH[t], 2), TIPN[t]) for t in JH})
# utcaszintű K=4 Jaccard (200a_konszenzus, MIN 40) – újraszámolva ugyanazzal a módszerrel
B = pickle.load(open('200a_alap.pkl', 'rb')); R = [r for r in B['rows'] if r['n'] >= 40]; CU = np.array([np.array(r['cnt']) @ M for r in R]); XU = np.sqrt(CU / CU.sum(1, keepdims=True))
labu = fcluster(linkage(XU, 'ward'), 4, 'maxclust'); ju = collections.defaultdict(list)
for b in range(60):
    cb = np.array([rng.multinomial(int(c.sum()), c / c.sum()) for c in CU]); lb = fcluster(linkage(np.sqrt(cb / cb.sum(1, keepdims=True)), 'ward'), 4, 'maxclust')
    for t in range(1, 5):
        A = set(np.where(labu == t)[0]); ju[t].append(max(len(A & set(np.where(lb == s)[0])) / len(A | set(np.where(lb == s)[0])) for s in range(1, 5)))
JU = {t: float(np.mean(ju[t])) for t in range(1, 5)}; baseu = CU.sum(0) / CU.sum(); TIPU = {}
for t in range(1, 5):
    p = CU[labu == t].sum(0) / CU[labu == t].sum(); lq = p / baseu; top = np.argsort(-lq)[:2]; TIPU[t] = ' + '.join(NEV7[j].split(',')[0].lower() for j in top)
print('utca típusok:', {t: (int((labu == t).sum()), round(JU[t], 2), TIPU[t]) for t in JU})
json.dump(dict(hex=dict(K=K, cellak=len(keys), tipusok={t: dict(db=int((labh == t).sum()), jaccard=round(JH[t], 3), jelleg=TIPN[t]) for t in JH}),
               utca=dict(K=4, egysegek=len(R), tipusok={t: dict(db=int((labu == t).sum()), jaccard=round(JU[t], 3), jelleg=TIPU[t]) for t in JU})), open('200k_stabilitas.json', 'w'), ensure_ascii=False, indent=1)
COL5 = ['#3f73aa'] * 5
fig = plt.figure(figsize=(12.4, 6.6)); gs = fig.add_gridspec(2, 3, width_ratios=[1.25, 1, 1.05], height_ratios=[1, 1])
ax = fig.add_subplot(gs[:, 0])
dn = dendrogram(Z, ax=ax, truncate_mode='lastp', p=24, link_color_func=lambda k: '#8a8a8a', no_labels=True)
ax.axhline(Z[-(K - 1), 2], color='#b8501f', lw=0.8, ls='--'); ax.text(ax.get_xlim()[1], Z[-(K - 1), 2], ' vágás: 5 típus', va='bottom', ha='right', fontsize=7.5, color='#b8501f')
ax.set_title('Negyedek (700 m-es hatszögek × év) dendrogramja', fontsize=9.5, fontweight='bold'); ax.set_ylabel('Ward-távolság'); ax.spines[['top', 'right']].set_visible(False)
ax2 = fig.add_subplot(gs[0, 1])
yy = np.arange(K); ax2.barh(yy, [JH[t] for t in range(1, K + 1)], color=['#3f73aa' if JH[t] >= 0.6 else '#c9c9c9' for t in range(1, K + 1)], height=0.6)
ax2.set_yticks(yy, [f'{t}. {TIPN[t]}' for t in range(1, K + 1)], fontsize=7.5); ax2.invert_yaxis(); ax2.axvline(0.6, color='#b8501f', lw=0.8, ls='--'); ax2.set_xlim(0, 1)
ax2.set_title('Negyedtípusok stabilitása (bootstrap-Jaccard)', fontsize=9.5, fontweight='bold'); ax2.spines[['top', 'right']].set_visible(False)
ax3 = fig.add_subplot(gs[1, 1]); yy = np.arange(4)
ax3.barh(yy, [JU[t] for t in range(1, 5)], color=['#3f73aa' if JU[t] >= 0.6 else '#c9c9c9' for t in range(1, 5)], height=0.6)
ax3.set_yticks(yy, [f'{t}. {TIPU[t]}' for t in range(1, 5)], fontsize=7.5); ax3.invert_yaxis(); ax3.axvline(0.6, color='#b8501f', lw=0.8, ls='--'); ax3.set_xlim(0, 1)
ax3.set_title('Utcatípusok stabilitása (bootstrap-Jaccard)', fontsize=9.5, fontweight='bold'); ax3.set_xlabel('0,6 alatt (szürke) a típus nem megbízható'); ax3.spines[['top', 'right']].set_visible(False)
inv = Transformer.from_crs(23700, 4326, always_xy=True).transform
ax4 = fig.add_subplot(gs[:, 2]); alap(ax4)
P, cc = [], []
for k, t in zip(keys, labh):
    if k[0] != 1929: continue
    P.append([inv(*p) for p in hexpoly(k[1])]); cc.append(COL5[t - 1] if JH[t] >= 0.6 else '#d4d4d4')
ax4.add_collection(PolyCollection(P, facecolors=cc, edgecolor='white', linewidth=0.4, zorder=2)); ax4.set_title('A negyedtípusok 1929-ben', fontsize=9.5, fontweight='bold')
h = [Patch(color=COL5[t - 1], label=f'{t}. {TIPN[t]}') for t in range(1, K + 1) if JH[t] >= 0.6] + [Patch(color='#d4d4d4', label='nem stabil típusba sorolt negyed')]
ax4.legend(handles=h, loc='lower left', fontsize=7, frameon=False)
fig.suptitle('Mennyire valódiak a típusok? Hierarchikus osztályozás és újramintavételezéses próba', fontsize=11.5, fontweight='bold', y=0.99)
fig.text(0.5, 0.935, FORR + ' 1906–1950, tíz idősík közös osztályozása; legalább 80 (negyed), ill. 40 (utca) üzleti tétel; 7 ágazati főcsoport.', ha='center', fontsize=7, color='#666')
plt.subplots_adjust(left=0.05, right=0.99, top=0.86, bottom=0.08, wspace=0.55, hspace=0.45)
fig.savefig(IMG + '200_abra2_tipusok_stabilitasa.png', dpi=170); fig.savefig(IMG + '200_abra2_tipusok_stabilitasa.pdf'); plt.close(fig)
pickle.dump(dict(keys=keys, lab=labh, JH=JH, TIPN=TIPN), open('200k_hex.pkl', 'wb'))
