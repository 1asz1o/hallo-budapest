# 270 – a honlapra került három forrópont-ábra (Getis–Ord Gi*): bérjövedelem 1933, családi ház és villa 1933,
# lift / központi fűtés / emeletszám 1942. Bemenet: a 269-es futás eredménye (269_gi.json: cellakulcsok, p, forró/hideg, szignifikancia),
# a honlap data mappája (keruletek_1936.json, duna.json). Kimenet: fp_ber33.png, fp_villa33.png, fp_korsz42.png (32 színű, optimalizált PNG).
# Használat: python3 k270_abrak.py <269_gi.json> <a honlap data mappája> <kimeneti mappa>
import json, os, sys, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.collections import PatchCollection
from shapely.geometry import shape
from shapely.ops import transform as stransform
from pyproj import Transformer
from PIL import Image
GI, D, KI = sys.argv[1], sys.argv[2].rstrip('/'), sys.argv[3]; os.makedirs(KI, exist_ok=True)
EREDM = {tuple(k.split('|')): v for k, v in json.load(open(GI, encoding='utf-8')).items()}
FWD = Transformer.from_crs('EPSG:4326', 'EPSG:23700', always_xy=True).transform
KER = [stransform(FWD, shape(f['geometry'])) for f in json.load(open(f'{D}/keruletek_1936.json', encoding='utf-8'))['features']]
DUNA = stransform(FWD, shape(json.load(open(f'{D}/duna.json', encoding='utf-8'))['features'][0]['geometry']))
C_FF, C_F, C_H, C_N = '#a50f15', '#ef6548', '#2c7fb8', '#d9d9d9'
plt.rcParams.update({'font.size': 9, 'savefig.bbox': 'tight'})
def geoms(g): return g.geoms if g.geom_type == 'MultiPolygon' else [g]
def kiterj(keys, pad=300):
    a = np.array(keys); return a[:, 0].min() * 200 - pad, (a[:, 0].max() + 1) * 200 + pad, a[:, 1].min() * 200 - pad, (a[:, 1].max() + 1) * 200 + pad
def terkep(ax, key, ext, lw_cold=0.6):
    r = EREDM[key]; sig = np.array(r['sig']); hot = np.array(r['hot']); p = np.array(r['p'])
    for pg in geoms(DUNA): x, y = pg.exterior.xy; ax.fill(x, y, color='#dbe9f6', lw=0, zorder=0)
    grey, ff, f, cold = [], [], [], []
    for (kx, ky), s, h, pv in zip(r['keys'], sig, hot, p):
        rect = Rectangle((kx * 200, ky * 200), 200, 200)
        (ff if (s and h and pv <= 0.001) else f if (s and h) else cold if s else grey).append(rect)
    ax.add_collection(PatchCollection(grey, facecolor=C_N, edgecolor='none', zorder=1))
    ax.add_collection(PatchCollection(f, facecolor=C_F, edgecolor='none', zorder=2))
    ax.add_collection(PatchCollection(ff, facecolor=C_FF, edgecolor='none', zorder=3))
    ax.add_collection(PatchCollection(cold, facecolor='white', edgecolor=C_H, linewidth=lw_cold, zorder=3))
    for g in KER:
        for pg in geoms(g): x, y = pg.exterior.xy; ax.plot(x, y, color='#6B6B6B', lw=0.4, zorder=4)
    ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    for s_ in ax.spines.values(): s_.set_visible(False)
def leptek(ax, ext):
    ax.plot([ext[0] + 500, ext[0] + 2500], [ext[2] + 500] * 2, color='black', lw=1.5, zorder=6)
    ax.text(ext[0] + 1500, ext[2] + 750, '2 km', ha='center', va='bottom', zorder=6, bbox=dict(facecolor='white', edgecolor='none', pad=0.6))
def ment(fig, nev):
    p = f'{KI}/{nev}'; fig.savefig(p, dpi=200); plt.close(fig)
    Image.open(p).convert('RGB').quantize(colors=32, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(p, optimize=True)
E33 = kiterj(EREDM[('1933', 'haz', 'ber')]['keys']); E42 = kiterj(EREDM[('1942', 'haz42', 'lift')]['keys'])
for key, nev in [(('1933', 'haz', 'ber'), 'fp_ber33.png'), (('1933', 'haz', 'villa'), 'fp_villa33.png')]:
    fig, ax = plt.subplots(figsize=(4.2, 4.2 * (E33[3] - E33[2]) / (E33[1] - E33[0])), layout='constrained')
    terkep(ax, key, E33); leptek(ax, E33); ment(fig, nev)
w = 6.3; h = (w / 3) * (E42[3] - E42[2]) / (E42[1] - E42[0]) + 0.25
fig, axs = plt.subplots(1, 3, figsize=(w, h), layout='constrained')
for ax, key, l in zip(axs, [('1942', 'haz42', 'lift'), ('1942', 'haz42', 'kf'), ('1942', 'haz42', 'em')], 'abc'):
    terkep(ax, key, E42, lw_cold=0.5); ax.text(0.0, 0.97, l, transform=ax.transAxes, fontweight='bold', va='top')
leptek(axs[0], E42); ment(fig, 'fp_korsz42.png')
