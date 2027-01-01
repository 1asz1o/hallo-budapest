# 202d – kétváltozós színezés a honlap 500 m-es celláira (ipar_500.json): tengelyértékek + szín; összehasonlító ábra
import json, numpy as np, math, collections, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Patch, Rectangle
from matplotlib import font_manager
for f in font_manager.findSystemFonts():
    if 'Inter' in f: font_manager.fontManager.addfont(f)
plt.rcParams.update({'font.family': 'Inter', 'font.size': 9, 'axes.edgecolor': '#999'})
D = '/home/claude/work/site/data/'; IMG = '/home/claude/work/site/img/'
P = json.load(open('202c_tengelyek.json')); SEC = P['SEC']; comp = np.array(P['comp']); S104 = np.array(P['S'])
F104 = json.load(open(D + 'cellatipusok_500m.json'))['features']
C104 = np.array([[f['properties']['profil'].get(s, 0) for s in SEC] for f in F104], float)
H = lambda C: np.sqrt(C / C.sum(1, keepdims=True))
mu = np.average(H(C104), 0, C104.sum(1))
assert np.allclose((H(C104) - mu) @ comp.T, S104)
q1 = np.quantile(S104[:, 0], [1 / 3, 2 / 3]); q2 = np.quantile(S104[:, 1], [1 / 3, 2 / 3])
# 3×3 kétváltozós paletta: oszlop = 1. tengely (kiskereskedelmi–ruházati, rózsaszín), sor = 2. tengely (irodai–pénzügyi, kék)
BIV = [['#e8e8e8', '#e4acac', '#c85a5a'], ['#b0d5df', '#ad9ea5', '#985356'], ['#64acbe', '#627f8c', '#574249']]
def osztaly(v, q): return 0 if v < q[0] else (1 if v < q[1] else 2)
def szin(s): return BIV[osztaly(s[1], q2)][osztaly(s[0], q1)]
G = json.load(open(D + 'racs/ipar_500.json'))
for f in G['features']:
    c = np.array([f['properties']['profil'].get(s, 0) for s in SEC], float)
    if c.sum() == 0: continue
    s = (np.sqrt(c / c.sum()) - mu) @ comp.T
    f['properties']['ax1'] = round(float(s[0]), 3); f['properties']['ax2'] = round(float(s[1]), 3); f['properties']['biv'] = szin(s)
json.dump(G, open(D + 'racs/ipar_500.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('ipar_500: cellák', len(G['features']), collections.Counter(f['properties'].get('biv') for f in G['features']).most_common(3))
json.dump(dict(q1=q1.tolist(), q2=q2.tolist(), biv=BIV), open('202d_lepcsok.json', 'w'))
# ---- összehasonlító ábra ----
TSZ = {}
for line in open('/home/claude/work/site/index.html', encoding='utf-8'):
    if line.startswith('const TIPUS = ['): break
import re
src = open('/home/claude/work/site/index.html', encoding='utf-8').read()
blk = src[src.index('const TIPUS = ['):src.index('];', src.index('const TIPUS = ['))]
TSZ = re.findall(r"szin:\s*'([^']+)'", blk) or re.findall(r'szin:"([^"]+)"', blk); TNEV = re.findall(r"nev:\s*'([^']+)'", blk) or re.findall(r'nev:"([^"]+)"', blk)
print('típusszínek', TSZ[:6], TNEV[:6])
KER = json.load(open(D + 'keruletek_1929_becsult.json')); DUNA = json.load(open(D + 'duna.json'))
def poly(g): return [g['coordinates'][0]] if g['type'] == 'Polygon' else [p[0] for p in g['coordinates']]
def alap(ax):
    for f in DUNA['features']:
        for p in poly(f['geometry']): ax.add_collection(PolyCollection([p], facecolor='#cfe0ea', edgecolor='none', zorder=0))
    for f in KER['features']:
        for p in poly(f['geometry']): ax.add_collection(PolyCollection([p], facecolor='none', edgecolor='#8a8a8a', linewidth=0.35, zorder=3))
    ax.set_xlim(18.99, 19.16); ax.set_ylim(47.445, 47.565); ax.set_aspect(1 / 0.6755); ax.axis('off')
K = json.load(open('202a_kritika.json')); M = json.load(open('202b_racseltolas.json'))
T = np.array([f['properties']['tipus'] for f in F104])
fig = plt.figure(figsize=(12.6, 9.4)); gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1])
a1 = fig.add_subplot(gs[0, 0]); alap(a1)
a1.add_collection(PolyCollection([f['geometry']['coordinates'][0] for f in F104], facecolors=[TSZ[t - 1] for t in T], edgecolor='white', linewidth=0.5, zorder=2))
a1.set_title('A) Eredeti ábrázolás: hat övezettípus', fontsize=10, fontweight='bold', loc='left')
a1.legend(handles=[Patch(color=TSZ[i], label=f'{i + 1}. {TNEV[i]}') for i in range(6)], loc='upper center', bbox_to_anchor=(0.5, 0.04), ncol=2, fontsize=6.8, frameon=False)
a2 = fig.add_subplot(gs[0, 1]); alap(a2)
a2.add_collection(PolyCollection([f['geometry']['coordinates'][0] for f in F104], facecolors=[szin(s) for s in S104], edgecolor='white', linewidth=0.5, zorder=2))
a2.set_title('B) Alternatíva: két folytonos tengely', fontsize=10, fontweight='bold', loc='left')
ins = a2.inset_axes([0.02, 0.03, 0.2, 0.2])
for i in range(3):
    for j in range(3): ins.add_patch(Rectangle((j, i), 1, 1, color=BIV[i][j]))
ins.set_xlim(0, 3); ins.set_ylim(0, 3); ins.set_xticks([]); ins.set_yticks([]); ins.set_aspect(1)
ins.set_xlabel('ruházati–kiskereskedelmi →', fontsize=6.5); ins.set_ylabel('irodai–pénzügyi →', fontsize=6.5)
for sp in ins.spines.values(): sp.set_visible(False)
a3 = fig.add_subplot(gs[1, 0])
for t in range(1, 7): a3.scatter(S104[T == t, 0], S104[T == t, 1], s=np.sqrt(C104[T == t].sum(1)) * 1.3, color=TSZ[t - 1], edgecolor='#333', linewidth=0.4, alpha=0.9, label=f'{t}.')
for q in q1: a3.axvline(q, color='#bbb', lw=0.6, ls=':')
for q in q2: a3.axhline(q, color='#bbb', lw=0.6, ls=':')
a3.set_xlabel('1. tengely: műszaki–irodai, termelő  ←→  ruházati–kiskereskedelmi'); a3.set_ylabel('2. tengely: műhelyes–ipari  ←→  irodai–pénzügyi')
a3.set_title('C) A cellák a két tengely terében, a régi típus színével', fontsize=10, fontweight='bold', loc='left'); a3.spines[['top', 'right']].set_visible(False)
from matplotlib.lines import Line2D
a3.legend(handles=[Line2D([], [], marker='o', ls='', ms=6, mfc=TSZ[t - 1], mec='#333', mew=0.4, label=f'{t}.') for t in range(1, 7)], title='régi típus (pontméret: tételszám)', fontsize=7, title_fontsize=7, frameon=False, ncol=6, loc='lower right')
a4 = fig.add_subplot(gs[1, 1]); jac = K['stabilitas']['jaccard']; yy = np.arange(6)
a4.barh(yy, [jac[str(t)] for t in range(1, 7)], color=[TSZ[t - 1] for t in range(1, 7)], height=0.6)
a4.axvline(0.6, color='#b8501f', lw=0.9, ls='--'); a4.text(0.61, -0.62, 'megbízhatósági küszöb (0,6)', fontsize=7, color='#b8501f')
a4.set_yticks(yy, [f'{t}. {TNEV[t - 1]}' for t in range(1, 7)], fontsize=7.5); a4.invert_yaxis(); a4.set_xlim(0, 1)
a4.set_xlabel('típusstabilitás újramintavételezés után (Jaccard-index)'); a4.spines[['top', 'right']].set_visible(False)
eg = [M[k]['azonos_tipus'] for k in M]
a4.set_title('D) Mennyire tartják magukat a típusok?', fontsize=10, fontweight='bold', loc='left')
fmt = lambda v: f'{v:.2f}'.replace('.', ',')
a4.text(0.0, -0.17, f"A rács 250 m-es eltolása után a tételek {min(eg)*100:.0f}–{max(eg)*100:.0f}%-a kap azonos típust.\n"
        f"A sziluett 2 típusnál a legjobb ({fmt(K['sziluett']['2'])}), 6 típusnál {fmt(K['sziluett']['6'])}.", transform=a4.transAxes, ha='left', va='top', fontsize=7.8, color='#333')
fig.suptitle('Egy adat, két ábrázolás: az 1929-es ipartopográfiai cellák', fontsize=12, fontweight='bold', y=0.985)
fig.text(0.5, 0.945, 'Forrás: budapesti telefonkönyv 1929, szaknévsor; Ferenczi L., Halló, Budapest!  500 m-es cellák legalább 30 tétellel (104 cella). '
         'B: tengelyek a magánszemélyek nélküli ágazati arányokból (főkomponensek), harmadokra bontva.', ha='center', fontsize=7, color='#666')
plt.subplots_adjust(left=0.05, right=0.985, top=0.91, bottom=0.12, wspace=0.28, hspace=0.24)
fig.savefig(IMG + '202_abra_ket_abrazolas_1929.png', dpi=170); fig.savefig(IMG + '202_abra_ket_abrazolas_1929.pdf'); plt.close(fig)
print('ábra kész')
