# 194d – statikus ábrák a Cégek nézethez: kis térképsorozat (állapot és változás), évenkénti nagy térképek, diagramok
import json, collections, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Patch
from matplotlib import font_manager
for f in font_manager.findSystemFonts():
    if 'Inter' in f: font_manager.fontManager.addfont(f)
plt.rcParams.update({'font.family': 'Inter', 'font.size': 9, 'axes.edgecolor': '#999', 'axes.labelcolor': '#333', 'xtick.color': '#555', 'ytick.color': '#555'})
SITE = '/home/claude/work/site/'; IMG = SITE + 'img/'
SEQ = ['#f3efe6', '#e3dcef', '#c6c4e2', '#9fb1d6', '#6f95c4', '#3f73aa', '#1f4f86']
DIV = ['#2c6aa0', '#7fb0d6', '#cfe1ee', '#e6e6e6', '#f6d0a8', '#e8935a', '#b8501f']
LQ = [0.5, 0.75, 1, 1.5, 2, 3]; DLQ = [-1, -0.5, -0.2, 0.2, 0.5, 1]
KER = json.load(open(SITE + 'data/keruletek_1936.json')); DUNA = json.load(open(SITE + 'data/duna.json'))
EXT = (18.97, 19.19, 47.42, 47.58)
def osztaly(v, lep):
    for i, t in enumerate(lep):
        if v < t: return i
    return len(lep)
def poly(g):
    if g['type'] == 'Polygon': return [g['coordinates'][0]]
    return [p[0] for p in g['coordinates']]
def alap(ax):
    for f in DUNA['features']:
        for p in poly(f['geometry']): ax.add_collection(PolyCollection([p], facecolor='#cfe0ea', edgecolor='none', zorder=0))
    for f in KER['features']:
        for p in poly(f['geometry']): ax.add_collection(PolyCollection([p], facecolor='none', edgecolor='#8a8a8a', linewidth=0.35, zorder=3))
    ax.set_xlim(EXT[0], EXT[1]); ax.set_ylim(EXT[2], EXT[3]); ax.set_aspect(1 / 0.6755); ax.axis('off')
def racs(ax, fajl, kulcs, lep, pal):
    F = json.load(open(SITE + 'data/racs/' + fajl))['features']
    P = [(f['geometry']['coordinates'][0], pal[osztaly(f['properties'][kulcs], lep)]) for f in F if kulcs in f['properties']]
    ax.add_collection(PolyCollection([p for p, _ in P], facecolors=[c for _, c in P], edgecolor='none', zorder=2)); return len(P)
def jelm(fig, lep, pal, cim, fmt=lambda v: f'{v:g}', loc='lower center', ncol=7):
    h = [Patch(color=pal[0], label=f'< {fmt(lep[0])}')] + [Patch(color=pal[i + 1], label=f'{fmt(lep[i])}–{fmt(lep[i + 1])}') for i in range(len(lep) - 1)] + [Patch(color=pal[-1], label=f'≥ {fmt(lep[-1])}')]
    fig.legend(handles=h, loc=loc, ncol=ncol, frameon=False, title=cim, fontsize=8, title_fontsize=8.5)
TK = [1906, 1917, 1929, 1936, 1945, 1947, 1948, 1949, 1950]   # 196: +1945 (okt. + pótfüzet), 1947
# 1) kis térképsorozat: állapot (jogi formás cégek telephelyi hányadosa, 500 m)
fig, axs = plt.subplots(3, 3, figsize=(9.6, 9.4))
for ax, ev in zip(axs.flat, TK):
    alap(ax); racs(ax, f'ceg{ev}_500.json', 'jlq', LQ, SEQ); ax.set_title(str(ev), fontsize=10, fontweight='bold')
fig.suptitle('Jogi formás cégek viszonylagos sűrűsége, 1906–1950 (telephelyi hányados, 500 m-es cellák)', fontsize=11, fontweight='bold', y=0.99)
jelm(fig, LQ, SEQ, 'a cella cégaránya a városi átlag hányszorosa (1 = átlag); legalább 10 előfizetős cellák')
fig.text(0.5, 0.945, 'Forrás: budapesti telefonkönyvek; Ferenczi L., Halló, Budapest! Kerülethatár: 1936. 1945: októberi kötet + pótfüzet.', ha='center', fontsize=7, color='#666')
plt.subplots_adjust(left=0.01, right=0.99, top=0.91, bottom=0.1, wspace=0.02, hspace=0.12); fig.savefig(IMG + '194_abra1_cegek_allapot_sorozat.png', dpi=170); fig.savefig(IMG + '194_abra1_cegek_allapot_sorozat.pdf'); plt.close(fig)
# 2) kis térképsorozat: változás
PAR = [(1906, 1917), (1917, 1929), (1929, 1936), (1936, 1945), (1945, 1947), (1947, 1948), (1948, 1949), (1949, 1950)]
fig, axs = plt.subplots(2, 4, figsize=(12.4, 7))
for ax, (a, b) in zip(axs.flat, PAR):
    alap(ax); racs(ax, f'cegv{a}_{b}_500.json', 'jdlq', DLQ, DIV); ax.set_title(f'{a} → {b}', fontsize=10, fontweight='bold')
fig.suptitle('A jogi formás cégek térbeli átrendeződése (a telephelyi hányados változása, 500 m)', fontsize=11, fontweight='bold', y=0.98)
jelm(fig, DLQ, DIV, 'kék: viszonylagos csökkenés, narancs: viszonylagos növekedés (a városi átlaghoz mérve)', fmt=lambda v: f'{v:+g}')
fig.text(0.5, 0.935, 'Forrás: budapesti telefonkönyvek; Ferenczi L., Halló, Budapest!', ha='center', fontsize=7, color='#666')
plt.subplots_adjust(left=0.01, right=0.99, top=0.89, bottom=0.12, wspace=0.02, hspace=0.1); fig.savefig(IMG + '194_abra2_cegek_valtozas_sorozat.png', dpi=170); fig.savefig(IMG + '194_abra2_cegek_valtozas_sorozat.pdf'); plt.close(fig)
# 3) évenkénti nagy térképek (200 m): telefonkönyvi évek telephelyi hányados, 1921 és 1941 cégszám
NB = [3, 5, 10, 20, 40, 80]
for ev in [1906, 1917, 1921, 1929, 1936, 1941, 1945, 1946, 1947, 1948, 1949, 1950]:
    fig, ax = plt.subplots(figsize=(7.2, 7.6)); alap(ax)
    if ev in (1921, 1941):
        racs(ax, f'ceg{ev}_200.json', 'jn' if ev == 1921 else 'sn', NB, SEQ)
        cim = {1921: 'Bejegyzett társas cégek főtelepe, 1921 (Cégmutató; cégszám, 200 m)', 1941: 'Cégtelefonkönyv, 1941 (válogatott jegyzék; cégszám, 200 m)'}[ev]
        jelm(fig, NB, SEQ, 'cégek száma a cellában', fmt=lambda v: f'{v:g}', ncol=4)
    else:
        racs(ax, f'ceg{ev}_200.json', 'jlq', LQ, SEQ); cim = f'Jogi formás cégek viszonylagos sűrűsége, {ev} (telephelyi hányados, 200 m)'
        jelm(fig, LQ, SEQ, 'a városi átlag hányszorosa (1 = átlag)', ncol=4)
    ax.set_title(cim, fontsize=10.5, fontweight='bold')
    fig.text(0.5, 0.005, 'Ferenczi L., Halló, Budapest! · CC BY 4.0', ha='center', fontsize=7, color='#666')
    plt.subplots_adjust(left=0.02, right=0.98, top=0.94, bottom=0.12); fig.savefig(IMG + f'194_terkep_cegek_{ev}.png', dpi=170); plt.close(fig)
# 4) diagramok
st = json.load(open('/home/claude/work/ceg/194c_stat.json'))['varos_cegarany']
V = json.load(open('/home/claude/work/ceg/valtozas.json')); R = {int(k): v for k, v in json.load(open('/home/claude/work/ceg/cegek_evenkent.json')).items()}
import textwrap
KJ = json.load(open(SITE + 'data/cegek_attekintes.json'))['kozjegyzoi']['evek']
fig, axs = plt.subplots(1, 3, figsize=(14, 4.6))
ax = axs[0]
x = [e for e in TK if f'{e}_j' in st]; ax.plot(x, [st[f'{e}_j'] for e in x], 'o-', color='#3f73aa', label='jogi formás cégek')
x2 = [e for e in TK if f'{e}_s' in st]; ax.plot(x2, [st[f'{e}_s'] for e in x2], 's-', color='#b8501f', label='szaknévsorhoz kapcsolt')
ax.set_title('Cégtételek aránya az előfizetők közt (%)', fontsize=9.5, fontweight='bold'); ax.legend(frameon=False, fontsize=8); ax.grid(axis='y', color='#eee')
ax = axs[1]
lab, val = [], []
for a, b in [(1906, 1917), (1917, 1929), (1929, 1936), (1936, 1945), (1945, 1947), (1947, 1948), (1948, 1949), (1949, 1950)]:
    A = [r for r in R[a] if r['jogi']]; ki = V[f'{a}_{b}']['ki']
    lab.append(f'{a}\n→{b}'); val.append(100 * sum(ki[str(r['i'])] != 'eltunt' for r in A) / len(A))
ax.bar(lab, val, color='#6f95c4'); [ax.text(i, v + 1.5, f'{v:.0f}%', ha='center', fontsize=8) for i, v in enumerate(val)]
ax.set_title('Újra megtalált cégek (%) – kísérleti', fontsize=9.5, fontweight='bold'); ax.set_ylim(0, 100); ax.grid(axis='y', color='#eee'); ax.tick_params(axis='x', labelsize=6.8)
ax = axs[2]
ev = sorted(KJ, key=int); ax.bar([int(e) for e in ev], [KJ[e]['ceg_egyseges'] for e in ev], color='#9fb1d6', label='cégek (egységesített)')
ax.plot([int(e) for e in ev], [KJ[e]['okirat'] for e in ev], '-', color='#1f4f86', lw=1.4, label='okiratok')
ax.set_title('Közjegyzői cégjegyzési okiratok, 1920–1944', fontsize=9.5, fontweight='bold'); ax.legend(frameon=False, fontsize=8); ax.grid(axis='y', color='#eee')
J = ['A szintkülönbség nagyrészt forrás- és módszerhatás (névmezők, szaknévsori kapcsolás), ezért a térképek a városi átlaghoz mérnek.',
     'Az A-évi jogi formás cégek közül a B-évi teljes névsorban név (1936 után hívószám) alapján újra megtaláltak aránya; OCR-zajos kapcsolás, alsó becslés.',
     'Évente hány okirat és hány különböző cég szerepel (BFL, Hungaricana; 179).']
for k, t in enumerate(J): fig.text(0.04 + k * 0.335, 0.02, textwrap.fill(t, 62), fontsize=7, color='#666', va='bottom')
plt.subplots_adjust(left=0.04, right=0.99, top=0.9, bottom=0.27, wspace=0.22); fig.savefig(IMG + '194_abra3_cegek_diagramok.png', dpi=170); fig.savefig(IMG + '194_abra3_cegek_diagramok.pdf'); plt.close(fig)
# 5) kerületi megoszlás évenként (a jogi formás cégek kerületenkénti telephelyi hányadosa) – kerület a térképi koordinátából
import shapely.geometry as sg
KP = [(f['properties']['kerulet'], sg.shape(f['geometry'])) for f in KER['features']]
OSSZ = {int(k): v for k, v in json.load(open('/home/claude/work/ceg/osszes_elofizeto.json')).items()}
def ker(lo, la):
    p = sg.Point(lo, la)
    for k, g in KP:
        if g.contains(p): return k
SOR = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XIV']
M = {}
for ev in TK:
    tot = collections.Counter(ker(lo, la) for lo, la in OSSZ[ev][::1] if lo is not None)
    fc = collections.Counter(ker(r['lon'], r['lat']) for r in R[ev] if r['jogi'] and r['lat'] is not None)
    T, Fn = sum(tot.values()), sum(fc.values())
    M[ev] = {k: (fc[k] / Fn) / (tot[k] / T) if tot[k] >= 30 and Fn else None for k in SOR}
fig, ax = plt.subplots(figsize=(10.4, 3.8))
import numpy as np
A = np.array([[M[e][k] if M[e][k] is not None else np.nan for e in TK] for k in SOR])
cm = matplotlib.colors.ListedColormap(DIV); nm = matplotlib.colors.BoundaryNorm([0, 0.5, 0.75, 0.9, 1.1, 1.33, 2, 10], cm.N)
ax.imshow(A, cmap=cm, norm=nm, aspect='auto')
ax.set_xticks(range(len(TK)), TK); ax.set_yticks(range(len(SOR)), [k + '.' for k in SOR])
for i in range(len(SOR)):
    for j in range(len(TK)):
        if not np.isnan(A[i, j]): ax.text(j, i, f'{A[i, j]:.2f}', ha='center', va='center', fontsize=7, color='#222')
ax.set_title('Jogi formás cégek kerületi telephelyi hányadosa (1 = városi átlag; a telefonkönyvi kerületjelek 1936-os határai: a mai XII. az I.-ben, a XIII. a VI.-ban)', fontsize=9.5, fontweight='bold')
plt.subplots_adjust(left=0.06, right=0.99, top=0.9, bottom=0.08); fig.savefig(IMG + '194_abra4_cegek_keruletek.png', dpi=170); fig.savefig(IMG + '194_abra4_cegek_keruletek.pdf'); plt.close(fig)
json.dump({str(e): {k: (round(v, 2) if v else None) for k, v in M[e].items()} for e in M}, open('/home/claude/work/ceg/194d_keruleti_lq.json', 'w'), indent=1)
print('ok')
