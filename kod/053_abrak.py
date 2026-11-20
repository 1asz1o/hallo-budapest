# 053 – a hálózati ábrák véglegesítése
import json, re, math, collections, sqlite3
import pandas as pd, numpy as np, networkx as nx, geopandas as gpd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch
OUT = '/home/claude/work/ing/abrak/'
CRED = '© 2026 Ferenczi László, CC BY 4.0'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9})
ROM = ['I','II','III','IV','V','VI','VII','VIII','IX','X']
KC = {'I': [19.020, 47.488], 'II': [19.022, 47.518], 'III': [19.038, 47.541], 'IV': [19.054, 47.493], 'V': [19.052, 47.508], 'VI': [19.072, 47.522], 'VII': [19.090, 47.505], 'VIII': [19.077, 47.490], 'IX': [19.078, 47.474], 'X': [19.140, 47.483]}
ker = gpd.read_file('/mnt/user-data/outputs/AI_BP_TELEFON/05_geokodolas/osm/038_keruletek_1929_becsult.geojson')
duna = gpd.read_file('/mnt/user-data/outputs/AI_BP_TELEFON/05_geokodolas/osm/038_duna.geojson')
F = pd.read_csv('051_tokearamlas.csv', sep=';')
A = F[F.tipus == 'mashol_bp'].copy()
VILLA = ['villa', 'családi villa', 'bérvilla', 'családi ház']
def flowmap(ax, od, title, unit, minv, fmt):
    duna.plot(ax=ax, color='#d7e7f0', edgecolor='none'); ker.boundary.plot(ax=ax, color='#b5b5b5', lw=.5, ls=':')
    mx = od.values.max(); out_ = od.sum(axis=1) - np.diag(od); in_ = od.sum(axis=0) - np.diag(od); net = out_ - in_
    for a in ROM:
        for b in ROM:
            v = od.loc[a, b]
            if a == b or v < minv: continue
            ax.add_patch(FancyArrowPatch(KC[a], KC[b], arrowstyle='-|>', mutation_scale=7 + 6 * v / mx, lw=0.4 + 5.5 * v / mx, color='#3f73aa', alpha=.55, connectionstyle='arc3,rad=0.18', shrinkA=11, shrinkB=11, zorder=3))
    nm = max(abs(net).max(), 1)
    for k in ROM:
        x, y = KC[k]; n = net[k]
        ax.scatter(x, y, s=140 + 700 * abs(n) / nm, color='#d95f02' if n > 0 else '#1b9e77', edgecolor='white', lw=1.4, zorder=5)
        ax.text(x, y, k, ha='center', va='center', fontsize=7.5, color='white', weight='bold', zorder=6)
        ax.text(x + 0.009, y + 0.004, fmt(n), fontsize=7, color='#333', zorder=6)
    ax.set_xlim(18.985, 19.165); ax.set_ylim(47.462, 47.552); ax.set_aspect(1 / math.cos(math.radians(47.5))); ax.set_axis_off()
    ax.set_title(title, loc='left', fontsize=9.5)
# --- 1. tőkeáramlás: darab + bérjövedelem ---
od = pd.crosstab(A.honnan, A.hova).reindex(index=ROM, columns=ROM).fillna(0)
odb = A.pivot_table(index='honnan', columns='hova', values='ber', aggfunc='sum').reindex(index=ROM, columns=ROM).fillna(0) / 1e6
fig, axs = plt.subplots(1, 2, figsize=(11.5, 5.6))
flowmap(axs[0], od, 'a) ingatlanok száma', 'db', 15, lambda n: f'{int(n):+d}')
flowmap(axs[1], odb, 'b) évi bérjövedelem (millió pengő)', 'MP', 0.25, lambda n: f'{n:+.1f}')
fig.legend([Line2D([0], [0], marker='o', color='w', markerfacecolor='#d95f02', ms=10), Line2D([0], [0], marker='o', color='w', markerfacecolor='#1b9e77', ms=10), Line2D([0], [0], color='#3f73aa', lw=3)],
           ['nettó „tőkeexportőr”: lakói máshol birtokolnak', 'nettó „tőkeimportőr”: házait máshol lakók birtokolják', 'áramlás: tulajdonos lakóhelye → ingatlan'], loc='lower center', ncol=3, frameon=False, fontsize=8)
fig.suptitle('Honnan hova áramlott a háztulajdon? Kerületek közti tőkeáramlás, 1933', x=0.01, ha='left', fontsize=12)
fig.text(0.01, 0.005, f'Nem helyben lakó, lokalizált magántulajdonosok (n={len(A)}). Nyíl: a) ≥15 ingatlan, b) ≥0,25 millió P. Forrás: ingatlan-címtár 1933, telefonkönyv 1929. 053. {CRED}', fontsize=6.3, color='#777')
fig.tight_layout(rect=(0, 0.06, 1, 0.95)); fig.savefig(OUT + '053_abra1_tokearamlas_db_ber.png', dpi=200); plt.close(fig)
# --- 2. budai második otthonok: villák pontszerűen ---
V = A[A.rendeltetes.isin(VILLA) & A.hova.isin(['I', 'II', 'III']) & A.honnan.isin(['IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X'])]
fig, ax = plt.subplots(figsize=(7.4, 6.2))
duna.plot(ax=ax, color='#d7e7f0', edgecolor='none'); ker.boundary.plot(ax=ax, color='#b5b5b5', lw=.5, ls=':')
for r in V.itertuples():
    ax.plot([r.olon, r.dlon], [r.olat, r.dlat], color='#7a5195', lw=.5, alpha=.35, zorder=2)
ax.scatter(V.olon, V.olat, s=9, color='#7a5195', zorder=3, label='a tulajdonos lakóhelye')
ax.scatter(V.dlon, V.dlat, s=14, marker='s', color='#ef5675', edgecolor='white', lw=.3, zorder=4, label='a villa / családi ház')
for k in ROM: ax.text(*KC[k], k, fontsize=8, color='#888', ha='center', va='center', zorder=1)
ax.set_xlim(18.93, 19.13); ax.set_ylim(47.455, 47.565); ax.set_aspect(1 / math.cos(math.radians(47.5))); ax.set_axis_off()
ax.legend(loc='lower right', fontsize=8, frameon=False)
ax.set_title('Budai második otthonok: pesti tulajdonosok villái és családi házai, 1933', loc='left', fontsize=11)
fig.text(0.01, 0.01, f'n={len(V)} budai (I–III. ker.) villa és családi ház pesti (IV–X. ker.) tulajdonossal.\nForrás: ingatlan-címtár 1933, telefonkönyv 1929. 053. {CRED}', fontsize=6.3, color='#777')
fig.tight_layout(); fig.savefig(OUT + '053_abra2_budai_masodotthonok.png', dpi=200); plt.close(fig)
# --- 3. elithálózat cégnevekkel ---
G = nx.read_graphml('051_elithalo.graphml')
comps = sorted(nx.connected_components(G), key=len, reverse=True)
kinds = lambda c: collections.Counter(G.nodes[n]['kind'] for n in c)
sel = [c for c in comps if len(kinds(c)) >= 2][:6]
COLK = {'szemely': '#4e79a7', 'ceg': '#f28e2b', 'haz': '#b0b0b0'}
def short(s):
    s = re.split(r'\s+mint\s+', s)[0]; s = re.sub(r'\s+budapesti$', '', s.strip())
    return s if len(s) <= 32 else s[:30] + '…'
fig, axs = plt.subplots(2, 3, figsize=(13, 8.6))
for ax, c in zip(axs.flat, sel):
    sg = G.subgraph(c); pos = nx.spring_layout(sg, seed=7, k=1.1 / math.sqrt(len(sg)) * 2.2, iterations=200)
    nx.draw_networkx_edges(sg, pos, ax=ax, edge_color='#c9c9c9', width=.7)
    for kd, shp in [('haz', 's'), ('szemely', 'o'), ('ceg', 'D')]:
        nl = [n for n in sg if sg.nodes[n]['kind'] == kd]
        nx.draw_networkx_nodes(sg, pos, nodelist=nl, ax=ax, node_color=COLK[kd], node_shape=shp, node_size=[(22 if kd == 'haz' else 40) + 16 * sg.degree(n) for n in nl], edgecolors='white', linewidths=.7)
    firms = sorted([n for n in sg if sg.nodes[n]['kind'] == 'ceg'], key=lambda n: -sg.degree(n))[:4]
    for n in firms:
        lb = short(sg.nodes[n]['label']); lb = lb if re.search(r'\b(Rt|rt|Bank|Társaság|Takarékpénztár|Vállalat|Egyesület|Szövetkezet|gyár|Gyár|Kft|Részvénytársaság|Intézet|Vasút|Csarnok|Fürdő)\b', lb) else '(egyéni cég)'
        x, y = pos[n]; ax.text(x, y + 0.07, lb, fontsize=6.6, ha='center', va='bottom', color='#7a3d0a', bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=.8), zorder=10)
    k = kinds(c); ax.set_title(f"{k['szemely']} személy · {k['ceg']} cég · {k['haz']} ház", fontsize=8.5); ax.set_axis_off()
for ax in list(axs.flat)[len(sel):]: ax.set_axis_off()
fig.legend([Line2D([0], [0], marker=m, color='w', markerfacecolor=COLK[k], ms=9) for k, m in [('szemely', 'o'), ('ceg', 'D'), ('haz', 's')]], ['személy (cégjegyző, névtelenítve)', 'cég (névvel)', 'ház'], loc='lower center', ncol=3, frameon=False, fontsize=8.5)
fig.suptitle('Személy–cég–ház hálózatok: a hat legnagyobb összefüggő csoport', x=0.01, ha='left', fontsize=12)
fig.text(0.01, 0.005, f'Közjegyzői okiratok 1925–1935 (1 076) × ingatlan-címtár 1933 × telefonkönyv 1929. Csúcsméret ∝ fokszám. 053. {CRED}', fontsize=6.3, color='#777')
fig.tight_layout(rect=(0, 0.04, 1, 0.96)); fig.savefig(OUT + '053_abra3_elithalo_cegnevekkel.png', dpi=200); plt.close(fig)
# --- 4. cégek közti összefonódás (közös cégjegyző) – kis panelek csoportonként ---
FIRMRE = re.compile(r'\b(Rt|rt|Bank|Társaság|Takarékpénztár|Vállalat|Egyesület|Szövetkezet|Szövetkezete|gyár|Gyár|Kft|Részvénytársaság|Intézet|Vasút|Csarnok)\b')
def canon(n):
    l = short(G.nodes[n]['label']); return re.sub(r'[\s\.,]+$', '', re.sub(r'\s+', ' ', l))
FF = nx.Graph(); meta = {}
for n in G:
    if not n.startswith('P:'): continue
    fs = sorted(set(canon(m) for m in G[n] if m.startswith('F:') and FIRMRE.search(G.nodes[m]['label'])))
    for f in fs: FF.add_node(f)
    for i in range(len(fs)):
        for j in range(i + 1, len(fs)):
            a_, b_ = fs[i], fs[j]; FF.add_edge(a_, b_, weight=FF[a_][b_]['weight'] + 1 if FF.has_edge(a_, b_) else 1)
for m in G:
    if m.startswith('F:') and FIRMRE.search(G.nodes[m]['label']):
        c = canon(m); d = meta.setdefault(c, {'haz': 0, 'jegyzo': 0})
        d['haz'] += sum(1 for x in G[m] if x.startswith('H:')); d['jegyzo'] += sum(1 for x in G[m] if x.startswith('P:'))
FF.remove_nodes_from([n for n in list(FF) if FF.degree(n) == 0])
cc = sorted(nx.connected_components(FF), key=len, reverse=True)
fig, axs = plt.subplots(3, 4, figsize=(15, 10.5))
for ax, c in zip(axs.flat, cc[:12]):
    H = FF.subgraph(c); pos = nx.kamada_kawai_layout(H) if len(H) > 2 else {n: (i, 0) for i, n in enumerate(H)}
    xs = [p[0] for p in pos.values()]; ys = [p[1] for p in pos.values()]
    nx.draw_networkx_edges(H, pos, ax=ax, width=[0.8 + 1.0 * H[u][v]['weight'] for u, v in H.edges], edge_color='#9fb3c8')
    nx.draw_networkx_nodes(H, pos, ax=ax, node_size=[70 + 12 * meta.get(n, {}).get('jegyzo', 0) for n in H], node_color=['#d95f02' if meta.get(n, {}).get('haz', 0) > 0 else '#f2b880' for n in H], edgecolors='white', linewidths=.8)
    for n, (x, y) in pos.items():
        lab = (n if len(n) <= 26 else n[:25] + '…') if FIRMRE.search(n) and not re.search(r'\bdr\b|báró', n) else '(egyéni cég)'
        hz = meta.get(n, {}).get('haz', 0)
        ax.text(x, y - 0.13, lab + (f' ({hz} ház)' if hz else ''), fontsize=6.2, ha='center', va='top', color='#333')
    pad = 0.35; ax.set_xlim(min(xs) - pad - .2, max(xs) + pad + .2); ax.set_ylim(min(ys) - pad - .1, max(ys) + pad)
    ax.set_axis_off(); ax.set_title(f'{len(H)} cég', fontsize=8, color='#666')
for ax in list(axs.flat)[len(cc[:12]):]: ax.set_axis_off()
fig.legend([Line2D([0], [0], marker='o', color='w', markerfacecolor='#d95f02', ms=10), Line2D([0], [0], marker='o', color='w', markerfacecolor='#f2b880', ms=10), Line2D([0], [0], color='#9fb3c8', lw=2.5)],
           ['cég saját házzal a címtárban (1933)', 'cég ház nélkül', 'közös cégjegyző (vastagság ∝ közös személyek száma)'], loc='lower center', ncol=3, frameon=False, fontsize=8.5)
fig.suptitle('Cégek összefonódása közös cégjegyzőkön keresztül – a 12 legnagyobb csoport', x=0.01, ha='left', fontsize=12)
fig.text(0.01, 0.005, f'Csúcsméret ∝ a cég ismert cégjegyzőinek száma. Összesen {FF.number_of_nodes()} összefonódott cég, {FF.number_of_edges()} kapcsolat. Közjegyzői okiratok 1925–1935. 053. {CRED}', fontsize=6.3, color='#777')
fig.tight_layout(rect=(0, 0.04, 1, 0.96)); fig.savefig(OUT + '053_abra4_ceg_osszefonodas.png', dpi=200); plt.close(fig)
# --- 5. tulajdonostípus × lakóágazat ---
B = pd.read_csv('048b_berlok.csv', sep=';')
TL = {'maganszemely': 'magánszemély', 'hazaspar': 'házaspár', 'tulajdonostarsak': 'tulajdonostársak', 'hagyatek': 'hagyaték', 'ceg': 'cég', 'egyesulet': 'egyesület, intézmény', 'egyhazi': 'egyházi', 'fovaros': 'főváros', 'allam': 'állam'}
rng = np.random.default_rng(53)
obs = pd.crosstab(B.tul_tipus, B.agazat); sims = []
for _ in range(1000):
    sh = B.agazat.copy()
    for k, idx in B.groupby('kerulet').groups.items(): sh.loc[idx] = rng.permutation(B.agazat.loc[idx].values)
    sims.append(pd.crosstab(B.tul_tipus, sh).reindex_like(obs).fillna(0).values)
S = np.array(sims); Z = (obs.values - S.mean(0)) / np.where(S.std(0) == 0, 1, S.std(0)); Lf = obs.values / np.where(S.mean(0) == 0, np.nan, S.mean(0))
Z = pd.DataFrame(Z, index=obs.index, columns=obs.columns); Lf = pd.DataFrame(Lf, index=obs.index, columns=obs.columns)
cols_ = obs.columns[obs.sum(axis=0) >= 80]; rows_ = [r for r in TL if r in obs.index]
Zs = Z.loc[rows_, cols_]; Ls = Lf.loc[rows_, cols_]; Os = obs.loc[rows_, cols_]
fig, ax = plt.subplots(figsize=(11.5, 5.6))
im = ax.imshow(Zs.clip(-8, 8).values, cmap='RdBu_r', vmin=-8, vmax=8, aspect='auto')
ax.set_yticks(range(len(rows_))); ax.set_yticklabels([f'{TL[r]} (n={int(Os.loc[r].sum())})' for r in rows_])
import textwrap
ax.set_xticks(range(len(cols_))); ax.set_xticklabels([textwrap.fill(c, 18) for c in cols_], rotation=60, ha='right', rotation_mode='anchor', fontsize=7)
for i in range(len(rows_)):
    for j in range(len(cols_)):
        if Os.iloc[i, j] >= 5 and abs(Zs.iloc[i, j]) >= 2: ax.text(j, i, f'{Ls.iloc[i, j]:.1f}', ha='center', va='center', fontsize=6.5, color='white' if abs(Zs.iloc[i, j]) > 5 else '#222')
cb = fig.colorbar(im, ax=ax, fraction=0.02, pad=0.01); cb.set_label('z (kerületen belüli permutáció)')
ax.set_title('Kinek a házában kik laktak? A tulajdonos típusa és a lakók ágazata', loc='left', fontsize=11)
fig.text(0.01, 0.005, f'Felirat: lift, ahol |z| ≥ 2 és n ≥ 5. n={len(B)} lakó. Telefonkönyv 1929 × ingatlan-címtár 1933. 053. {CRED}', fontsize=6.3, color='#777')
fig.tight_layout(); fig.savefig(OUT + '053_abra5_tulajdonostipus_lakok.png', dpi=200); plt.close(fig)
json.dump(dict(ceg_halo=dict(ceg=FF.number_of_nodes(), kapcsolat=FF.number_of_edges(), komponens=len(cc), legnagyobb=[len(c) for c in cc[:8]]), villa_n=len(V)), open('053_stat.json', 'w'), ensure_ascii=False, indent=1)
print(FF.number_of_nodes(), FF.number_of_edges(), [len(c) for c in cc[:12]], len(V))
