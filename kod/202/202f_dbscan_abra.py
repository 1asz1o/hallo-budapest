# 202f – DBSCAN/HDBSCAN térképek és érzékenység; a perifériás ipari sűrűsödések és a régi 3–6. típus egybeesése
import json, numpy as np, collections, warnings, matplotlib
warnings.filterwarnings('ignore'); matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.lines import Line2D
from matplotlib import font_manager
from shapely.geometry import shape, Point
from shapely.strtree import STRtree
from sklearn.cluster import DBSCAN, HDBSCAN
exec(open('202e_dbscan.py').read().split("OUT = {'csoportok'")[0]); MS = 10
for f in font_manager.findSystemFonts():
    if 'Inter' in f: font_manager.fontManager.addfont(f)
plt.rcParams.update({'font.family': 'Inter', 'font.size': 9, 'axes.edgecolor': '#999'})
IMG = '/home/claude/work/site/img/'
G = json.load(open(D + 'racs/ipar_500.json'))['features']; geoms = [shape(f['geometry']) for f in G]; tip = [f['properties']['tipus'] for f in G]; tree = STRtree(geoms)
def celltip(lon, lat):
    for i in tree.query(Point(lon, lat)):
        if geoms[i].contains(Point(lon, lat)): return tip[i]
R = {}
for g in ['Gép, jármű, villamos ipar', 'Fa-, építő- és vegyipar']:
    L = P[g]; X = np.array([(a, b) for a, b, _, _ in L]); lab = DBSCAN(eps=200, min_samples=MS).fit_predict(X)
    big = collections.Counter(lab[lab >= 0]).most_common(1)[0][0]; per = [L[i] for i in range(len(L)) if lab[i] >= 0 and lab[i] != big]
    ct = [celltip(p[2], p[3]) for p in per]; c = collections.Counter(ct)
    R[g] = dict(periferias_klaszter=len(set(lab[(lab >= 0) & (lab != big)])), tetel=len(per), tipus_megoszlas={str(k): v for k, v in c.items()}, tipus_3_6_arany=round(sum(v for k, v in c.items() if k in (3, 4, 5, 6)) / max(1, len(ct)), 3))
    print(g, R[g])
json.dump(R, open('202f_periferia.json', 'w'), ensure_ascii=False, indent=1)
# ---- ábra ----
KER = json.load(open(D + 'keruletek_1929_becsult.json')); DUNA = json.load(open(D + 'duna.json'))
def poly(g): return [g['coordinates'][0]] if g['type'] == 'Polygon' else [p[0] for p in g['coordinates']]
def alap(ax):
    for f in DUNA['features']:
        for p in poly(f['geometry']): ax.add_collection(PolyCollection([p], facecolor='#cfe0ea', edgecolor='none', zorder=0))
    for f in KER['features']:
        for p in poly(f['geometry']): ax.add_collection(PolyCollection([p], facecolor='none', edgecolor='#9a9a9a', linewidth=0.3, zorder=1))
    ax.set_xlim(18.99, 19.16); ax.set_ylim(47.445, 47.565); ax.set_aspect(1 / 0.6755); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_color('#ddd')
GR = ['Iroda, pénzügy, jog', 'Gép, jármű, villamos ipar', 'Fa-, építő- és vegyipar']
ROWS = [('DBSCAN, sugár 100 m', lambda X: DBSCAN(eps=100, min_samples=MS).fit_predict(X)), ('DBSCAN, sugár 200 m', lambda X: DBSCAN(eps=200, min_samples=MS).fit_predict(X)),
        ('HDBSCAN (változó sűrűség)', lambda X: HDBSCAN(min_cluster_size=15, min_samples=MS).fit_predict(X))]
C_BIG, C_OTH, C_NOISE = '#2c4f7c', '#e8853a', '#cfcfcf'
fig = plt.figure(figsize=(12.6, 15.0)); gs = fig.add_gridspec(4, 3, height_ratios=[1, 1, 1, 0.6])
for c, g in enumerate(GR):
    L = P[g]; X = np.array([(a, b) for a, b, _, _ in L]); LL = np.array([(lo, la) for _, _, lo, la in L])
    for r, (nev, fn) in enumerate(ROWS):
        ax = fig.add_subplot(gs[r, c]); alap(ax); lab = fn(X); cnt = collections.Counter(lab[lab >= 0]); big = cnt.most_common(1)[0][0] if cnt else None
        col = np.where(lab < 0, 0, np.where(lab == big, 2, 1))
        for k, cc, z, sz in [(0, C_NOISE, 2, 1.2), (2, C_BIG, 3, 1.6), (1, C_OTH, 4, 2.2)]:
            m = col == k; ax.scatter(LL[m, 0], LL[m, 1], s=sz, color=cc, lw=0, zorder=z)
        share = cnt[big] / len(lab) if cnt else 0
        ax.text(0.02, 0.02, f'{len(cnt)} klaszter · zaj {np.mean(lab < 0):.0%} · legnagyobb {share:.0%}'.replace('%', ' %').replace(' %', '%'), transform=ax.transAxes, fontsize=7.3, color='#333')
        if r == 0: ax.set_title(f'{g}\n({len(L)} tétel)', fontsize=9.5, fontweight='bold')
        if c == 0: ax.set_ylabel(nev, fontsize=9.5, fontweight='bold')
ax = fig.add_subplot(gs[3, :2]); J = json.load(open('202e_dbscan.json')); EPS = [100, 150, 200, 300, 400]
SZ = {'Ruházat, kiskereskedelem': '#c85a5a', 'Iroda, pénzügy, jog': '#2a78d6', 'Gép, jármű, villamos ipar': '#6250d6', 'Fa-, építő- és vegyipar': '#1baf7a', 'Élelmiszer, vendéglátás': '#eda100'}
for g, cc in SZ.items():
    ax.plot(EPS, [J['dbscan'][g][str(e)]['legnagyobb_arany'] for e in EPS], '-o', color=cc, ms=4, lw=1.6, label=g)
ax.set_xticks(EPS); ax.set_xlabel('DBSCAN keresési sugár (m)'); ax.set_ylabel('a legnagyobb klaszter\naránya a tételekből'); ax.set_ylim(0, 1)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f'{v:.0%}')); ax.spines[['top', 'right']].set_visible(False)
ax.legend(fontsize=7.3, frameon=False, ncol=1, loc='lower right'); ax.set_title('Érzékenység: 100 és 150 m között a kép „átbillen”', fontsize=9.5, fontweight='bold', loc='left')
ax2 = fig.add_subplot(gs[3, 2]); ax2.axis('off')
ax2.legend(handles=[Line2D([], [], marker='o', ls='', color=C_BIG, label='legnagyobb klaszter'), Line2D([], [], marker='o', ls='', color=C_OTH, label='további klaszterek'), Line2D([], [], marker='o', ls='', color=C_NOISE, label='zaj (egyik klaszterbe sem tartozik)')], loc='upper left', frameon=False, fontsize=8.5)
t = (f"200 m-en az óriásklaszteren kívüli ipari sűrűsödések\n"
     f"tételeinek {R['Gép, jármű, villamos ipar']['tipus_3_6_arany']:.0%} (gép–jármű), ill. {R['Fa-, építő- és vegyipar']['tipus_3_6_arany']:.0%} (fa–építő–vegyi)\n"
     f"esik a régi periférikus (3–6.) típusú cellákba.")
ax2.text(0, 0.35, t, fontsize=8, color='#333', va='top')
fig.suptitle('Rács nélküli sűrűségalapú klaszterezés (DBSCAN, HDBSCAN), 1929', fontsize=12, fontweight='bold', y=0.99)
fig.text(0.5, 0.965, 'Forrás: budapesti telefonkönyv 1929, szaknévsor; Ferenczi L., Halló, Budapest!  Minimális pontszám 10 (HDBSCAN: legkisebb klaszter 15 tétel); EOV-vetület.',
         ha='center', fontsize=7, color='#666')
plt.subplots_adjust(left=0.05, right=0.99, top=0.935, bottom=0.04, wspace=0.03, hspace=0.18)
fig.savefig(IMG + '202_abra_dbscan_1929.png', dpi=160); fig.savefig(IMG + '202_abra_dbscan_1929.pdf'); plt.close(fig); print('kész')
