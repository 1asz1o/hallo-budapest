# N007b – ábrák: (1) idősor: a háló sűrűsége és az új, több cégnél egyszerre feltűnő jegyzők; (2) a gerinc két ablakban
import json, collections, csv, sys
import numpy as np, igraph as ig
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT = '/home/claude/N007/out/'
S = json.load(open(OUT + 'N007_stat.json'))
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9})
CRED = '© 2026 Ferenczi László, CC BY 4.0'
W = ['1920–1924', '1925–1929', '1930–1934', '1935–1939', '1940–1944']
fig, axs = plt.subplots(1, 3, figsize=(12.5, 3.9))
axs[0].bar(W, [S[w]['legalabb3_cegnel'] for w in W], color='#33415c'); axs[0].set_title('Legalább három cégnél jegyző személy\n(időablakonként)', loc='left', fontsize=9)
axs[1].bar(W, [S[w]['gerinc_el'] for w in W], color='#33415c', label='gerinc-él (a véletlennél erősebb kapcsolat)')
for i, w in enumerate(W):
    h = S[w].get('gerinc_el_hordozoja')
    if h: axs[1].bar(w, h.get('uj', 0), color='#d1495b', label='ebből: csak az ablakban új jegyzők hordozzák' if i == 3 else None)
axs[1].legend(fontsize=7, frameon=False, loc='upper left'); axs[1].set_title('Cégek közötti gerinc-élek\n(közös jegyző, hipergeometrikus szűrő)', loc='left', fontsize=9)
Y = sorted(int(y) for y in S['uj_jegyzok_evjarat']); v = [S['uj_jegyzok_evjarat'][str(y)]['arany_harom'] * 100 for y in Y]
axs[2].plot(Y, v, marker='o', ms=3, color='#d1495b'); axs[2].axvspan(1937.5, 1942.5, color='#edae49', alpha=0.25)
axs[2].set_title('Új jegyzők, akik belépésük után 3 éven belül\nlegalább három cégnél jegyeznek (%)', loc='left', fontsize=9)
for a in axs:
    a.spines[['top', 'right']].set_visible(False)
    for t in a.get_xticklabels(): t.set_fontsize(7.5)
fig.suptitle('A budapesti cégjegyzési háló 1920–1944 (BFL közjegyzői okiratok)', x=0.01, ha='left', fontsize=10.5)
fig.text(0.01, 0.005, 'Egy személy = név + lakcím; egy cég = egységesített cégazonosító. A sárga sáv: 1938–1942. ' + CRED, fontsize=6.5, color='#666')
fig.tight_layout(rect=(0, 0.03, 1, 0.92)); fig.savefig(OUT + 'N007_abra1_idosor.png', dpi=200); plt.close(fig)

# (2) gerinc 1935–1939 és 1940–1944, csomópontszín a cégtípus szerint
sys.argv = ['x']
ns = {}; exec(open('/home/claude/N007/N007a_kozjegyzoi_halo_1920_1944.py', encoding='utf-8').read().split('ST = dict(rekord')[0], ns)
tip, CEG = ns['tip'], ns['CEG']
E = collections.defaultdict(list)
for r in csv.DictReader(open(OUT + 'N007_gerinc_elek.csv', encoding='utf-8'), delimiter=';'): E[r['ablak']].append((r['ceg_a'], r['ceg_b'], int(r['kozos_jegyzo'])))
COL = {'pénzügy': '#33415c', 'közlekedés': '#d1495b', 'szövetkezet': '#66a182', 'ingatlan': '#edae49', 'ipar': '#8d6a9f', 'kereskedelem': '#00798c', 'sajtó': '#a05195', 'egyéb': '#bbbbbb'}
fig, axs = plt.subplots(1, 2, figsize=(13, 6.6))
for ax, w in zip(axs, ['1935–1939', '1940–1944']):
    nodes = sorted({x for a, b, _ in E[w] for x in (a, b)}); ix = {n: i for i, n in enumerate(nodes)}
    g = ig.Graph(n=len(nodes), edges=[(ix[a], ix[b]) for a, b, _ in E[w]])
    lay = g.layout_fruchterman_reingold(niter=2000, seed=None) if False else g.layout_fruchterman_reingold(niter=2000)
    xy = np.array(lay.coords)
    for a, b, wt in E[w]: ax.plot(*xy[[ix[a], ix[b]]].T, color='#999', lw=0.4 + 0.3 * wt, zorder=1)
    deg = np.array(g.degree())
    ax.scatter(xy[:, 0], xy[:, 1], s=8 + 6 * deg, c=[COL[tip(n)] for n in nodes], edgecolor='white', lw=0.4, zorder=2)
    comps = sorted(g.connected_components(), key=len, reverse=True)[:6]
    for c in comps:
        i = max(c, key=lambda j: deg[j]); cx, cy = xy[c].mean(0); r = np.ptp(xy[c][:, 1]) / 2 if len(c) > 1 else 0
        ax.annotate(f"{CEG[nodes[i]]['egyseges_nev'][:38]}\n+ {len(c) - 1} cég", (cx, cy + r), fontsize=6.3, ha='center', va='bottom',
                    xytext=(0, 6), textcoords='offset points', color='#222', bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='none', alpha=0.85))
    ax.set_title(f'{w}: {len(nodes)} cég, {len(E[w])} gerinc-él', loc='left', fontsize=9.5); ax.set_axis_off()
for t, c in COL.items(): axs[1].scatter([], [], c=c, s=25, label=t)
axs[1].legend(fontsize=7.5, frameon=False, loc='lower right', title='cégtípus (névből)', title_fontsize=7.5)
fig.suptitle('Összefonódott cégek a közös cégjegyzők gerinchálójában', x=0.01, ha='left', fontsize=10.5)
fig.text(0.01, 0.005, 'Csak a véletlennél erősebb kapcsolatok (hipergeometrikus próba, Bonferroni, α = 0,01). Felirat: a hat legnagyobb csoport legtöbb kapcsolatú cége. ' + CRED, fontsize=6.5, color='#666')
fig.tight_layout(rect=(0, 0.03, 1, 0.95)); fig.savefig(OUT + 'N007_abra2_gerinc.png', dpi=200); plt.close(fig)
print('ok')
