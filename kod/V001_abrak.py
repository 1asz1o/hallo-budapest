# V001 – ábrák: (1) megmaradási arány 1929→1936 ágazatonként, 95%-os intervallummal; (2) 500 m-es cellák térképe
import json, math, csv, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
P = '/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/'; O = 'out/'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.edgecolor': '#8a8a86', 'axes.labelcolor': '#3a3a38', 'xtick.color': '#3a3a38', 'ytick.color': '#3a3a38'})
S = list(csv.DictReader(open(O + 'V001_megmaradas_1929_1936.csv', encoding='utf-8')))
ossz = float([r for r in S if r['dimenzio'] == 'ossz'][0]['arany'])
ag = [r for r in S if r['dimenzio'] == 'agazat' and r['kategoria'] not in ('nincs térképen',) and int(r['fotetel_1929']) >= 150]
ag.sort(key=lambda r: float(r['arany']))
fig, ax = plt.subplots(figsize=(7.2, 6.4))
for i, r in enumerate(ag):
    p = float(r['arany']); n = int(r['fotetel_1929']); se = 1.96 * math.sqrt(p * (1 - p) / n)
    ax.plot([p - se, p + se], [i, i], color='#9ec5f4', lw=4, solid_capstyle='round')
    ax.plot(p, i, 'o', color='#256abf', ms=6, mec='white', mew=1.5)
    ax.text(p + se + 0.004, i, f"{p*100:.0f}%  (n = {n:,})".replace(',', ' '), va='center', fontsize=7.5, color='#5a5a57')
ax.axvline(ossz, color='#8a8a86', lw=1, ls=(0, (3, 3)))
ax.text(ossz, len(ag) - 0.3, f' összesen {ossz*100:.1f}%', fontsize=7.5, color='#5a5a57', va='bottom')
ax.set_yticks(range(len(ag))); ax.set_yticklabels([r['kategoria'] for r in ag])
ax.set_xlim(0.30, 0.62); ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
ax.grid(axis='x', color='#e6e5e1', lw=0.6); ax.set_axisbelow(True)
ax.set_xlabel('1929-es főtételek, amelyek az 1936-os kötetben is megtalálhatók')
fig.suptitle('1. ábra. Telefon-előfizetők megmaradása 1929 → 1936,\naz 1929-es szaknévsori ágazat szerint (pont: arány; sáv: 95%-os intervallum)', fontsize=9.5, x=0.01, ha='left')
fig.text(0.01, 0.005, 'Forrás: Budapesti telefonkönyvek 1929, 1936 (Hungaricana, FSZEK); feldolgozás és © Ferenczi László, CC BY 4.0', fontsize=6.5, color='#8a8a86')
fig.tight_layout(rect=(0, 0.02, 1, 0.97)); fig.savefig(O + 'V001_abra1_agazatok.png', dpi=200); plt.close(fig)

C = json.load(open(O + 'V001_cellak_500m.json'))
cmap = LinearSegmentedColormap.from_list('div', ['#d03b3b', '#ec9a8f', '#f0efec', '#86b6ef', '#1c5cab'])
fig, ax = plt.subplots(figsize=(7.2, 7.2))
try:
    D = json.load(open(P + 'duna.json'))
    for f in D.get('features', [D]):
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']] if g['type'] == 'Polygon' else []
        for poly in polys:
            xs, ys = zip(*poly[0]); ax.fill(xs, ys, color='#dfe9f5', lw=0, zorder=0)
        if g['type'] in ('LineString', 'MultiLineString'):
            for l in (g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]):
                xs, ys = zip(*l); ax.plot(xs, ys, color='#b7d3f6', lw=2, zorder=0)
except Exception as e: print('duna:', e)
sc = ax.scatter([c['lon'] for c in C], [c['lat'] for c in C], c=[c['arany'] for c in C], s=[8 + c['n'] / 6 for c in C],
                cmap=cmap, norm=TwoSlopeNorm(vcenter=ossz, vmin=0.25, vmax=0.65), edgecolors='white', linewidths=0.8, zorder=2)
ax.set_aspect(1 / math.cos(math.radians(47.5))); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values(): s.set_visible(False)
cb = fig.colorbar(sc, ax=ax, shrink=0.55, pad=0.01); cb.ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
cb.set_label('megmaradási arány (szürke = városi átlag)', fontsize=8)
fig.suptitle('2. ábra. Telefon-előfizetők megmaradása 1929 → 1936, 500 m-es cellánként\n(legalább 20 tétel; a kör mérete az 1929-es tételszámmal arányos)', fontsize=9.5, x=0.01, ha='left')
ax.set_xlim(18.95, 19.20); ax.set_ylim(47.42, 47.58)
fig.text(0.01, 0.01, 'Forrás: Budapesti telefonkönyvek 1929, 1936 (Hungaricana, FSZEK); feldolgozás és © Ferenczi László, CC BY 4.0', fontsize=6.5, color='#8a8a86')
fig.tight_layout(rect=(0, 0.02, 1, 0.95)); fig.savefig(O + 'V001_abra2_cellak.png', dpi=200); plt.close(fig)
