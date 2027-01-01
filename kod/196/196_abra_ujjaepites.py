# 196 – ábra: a telefonhálózat újjáépülése 1945–1947 (térképsorozat a kötetek geokódolt tételeiből + központnév szerinti számok)
import json, re, collections, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib import font_manager
for f in font_manager.findSystemFonts():
    if 'Inter' in f: font_manager.fontManager.addfont(f)
plt.rcParams.update({'font.family': 'Inter', 'font.size': 9})
SITE = '/home/claude/work/site/'; IMG = SITE + 'img/'
KER = json.load(open(SITE + 'data/keruletek_1948.json')); DUNA = json.load(open(SITE + 'data/duna.json'))
EXT = (18.97, 19.19, 47.42, 47.58)
def poly(g): return [g['coordinates'][0]] if g['type'] == 'Polygon' else [p[0] for p in g['coordinates']]
def alap(ax):
    for f in DUNA['features']:
        for p in poly(f['geometry']): ax.add_collection(PolyCollection([p], facecolor='#cfe0ea', edgecolor='none', zorder=0))
    for f in KER['features']:
        for p in poly(f['geometry']): ax.add_collection(PolyCollection([p], facecolor='none', edgecolor='#8a8a8a', linewidth=0.35, zorder=3))
    ax.set_xlim(*EXT[:2]); ax.set_ylim(*EXT[2:]); ax.set_aspect(1 / 0.6755); ax.axis('off')
K = [('1945. április', 'g_1945-04_beturendes.json'), ('1945. július', 'g_1945-07_beturendes.json'), ('1945. október', 'g_1945-10_beturendes.json'),
     ('1945. okt. pótfüzet', 'g_1945-10_potfuzet.json'), ('1946. jan. pótfüzet', 'g_1946-01_potfuzet.json'), ('1947. január', 'g1947.json')]
S = json.load(open('196_halozat_ujjaepites.json'))
fig = plt.figure(figsize=(12, 8.2))
for i, (c, f) in enumerate(K):
    ax = fig.add_subplot(2, 4, i + 1 + (i >= 3)); alap(ax)
    T = [t for t in json.load(open(f)) if t['szakasz'] == 'budapest' and t.get('lat')]
    hat = [t for t in T if re.match(r'\d{3}-\d{3}$', t['szam'] or '')]; kp = [t for t in T if t not in hat]
    ax.scatter([t['lon'] for t in hat], [t['lat'] for t in hat], s=1.2, c='#1f4f86', lw=0, alpha=.55, zorder=4)
    ax.scatter([t['lon'] for t in kp], [t['lat'] for t in kp], s=4, c='#b8501f', lw=0, alpha=.9, zorder=5)
    ax.set_title(f'{c}\n{len(T):,} tétel a térképen'.replace(',', ' '), fontsize=9)
ax = fig.add_subplot(2, 4, 4)
kp = ['Teréz', 'Krisztina', 'Óbuda', 'Kőbánya', 'Erzsébet', 'Kispest', 'Zugló', 'József', 'Lipót', 'Újpest']
cs = list(S)[:5]; import numpy as np
M = np.array([[S[c]['kozpontok'].get(k, 0) for c in cs] for k in kp])
im = ax.imshow(M, cmap='Oranges', aspect='auto')
ax.set_yticks(range(len(kp)), kp, fontsize=8); ax.set_xticks(range(len(cs)), ['ápr.', 'júl.', 'okt.', 'okt. p.', '46 jan. p.'], fontsize=8)
for (r, c), v in np.ndenumerate(M):
    if v: ax.text(c, r, v, ha='center', va='center', fontsize=7, color='#222' if v < 120 else 'white')
ax.set_title('Központnév + rövid szám\n(kézi kapcsolású állomások)', fontsize=9)
ax = fig.add_subplot(2, 4, 8)
cs = list(S); x = range(len(cs))
ax.bar(x, [S[c]['hatjegyu'] for c in cs], color='#1f4f86', label='hatjegyű szám (automata)')
ax.bar(x, [S[c]['kozpontnev'] for c in cs], bottom=[S[c]['hatjegyu'] for c in cs], color='#b8501f', label='központnév + rövid szám')
ax.set_xticks(list(x), ['45 ápr.', '45 júl.', '45 okt.', 'okt. p.', '46 jan. p.', '47 jan.'], rotation=40, fontsize=7.5)
ax.set_title('Tételek hívószám-típus szerint\n(Budapest és környék)', fontsize=9); ax.legend(fontsize=7, frameon=False); ax.spines[['top', 'right']].set_visible(False)
fig.suptitle('A budapesti telefonhálózat újjáépülése 1945–1947 a telefonkönyvek szerint', fontsize=12, x=0.02, ha='left')
fig.text(0.02, 0.01, 'Kék: hatjegyű (automata) szám; narancs: központnév + rövid szám. A pótfüzetek csak az alapkötet óta új vagy változott tételeket tartalmazzák.\n'
         'Forrás: budapesti távbeszélő-névsorok (Hungaricana), saját OCR és geokódolás. © Ferenczi László, CC BY 4.0', fontsize=7, color='#555')
plt.subplots_adjust(left=0.02, right=0.99, top=0.88, bottom=0.09, wspace=0.25, hspace=0.3)
fig.savefig(IMG + '196_abra_halozat_ujjaepites_1945_1947.png', dpi=160); fig.savefig(IMG + '196_abra_halozat_ujjaepites_1945_1947.pdf'); print('ok')
