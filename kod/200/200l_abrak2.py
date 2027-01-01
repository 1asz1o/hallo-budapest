import json, collections, numpy as np, matplotlib, pickle
matplotlib.use('Agg')
exec(open('200k_abrak.py').read().split('# ---------- 1.')[0])
from matplotlib.colors import LinearSegmentedColormap, LogNorm, TwoSlopeNorm
# ---------- 3. kerülethatár ----------
K = json.load(open('200d_kerulethatar.json')); R = json.load(open('200d2_hatarutcak.json'))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.4, 6.3), gridspec_kw=dict(width_ratios=[1.25, 1]))
SEM = [('forras', 'a forrásban szereplő kerület', '#2a78d6', 0), ('regi10', 'régi, 10 kerületes beosztás (1929)', '#eb6834', 1), ('uj14', '14 kerületes beosztás (1947)', '#1baf7a', 2)]
EV = sorted(K, key=int)
for s, n, c, o in SEM:
    x = np.arange(len(EV)) + (o - 1) * 0.22
    y = [K[e][s]['hatas'] if s in K[e] else np.nan for e in EV]; lo = [K[e][s]['ci'][0] if s in K[e] else np.nan for e in EV]; hi = [K[e][s]['ci'][1] if s in K[e] else np.nan for e in EV]
    a1.vlines(x, lo, hi, color=c, lw=1.2, alpha=0.7); a1.plot(x, y, 'o', color=c, ms=5, label=n)
a1.axhline(0, color='#555', lw=0.8); a1.set_xticks(range(len(EV)), EV); a1.spines[['top', 'right']].set_visible(False)
a1.set_ylabel('hasonlóság-többlet azonos kerületen belül\n(azonos távolságú szomszédokhoz képest; 0–1 skála)')
a1.set_title('Mennyire törik meg az utcák jellege a kerülethatáron?', fontsize=9.5, fontweight='bold')
a1.legend(frameon=False, fontsize=7.5, loc='upper center', bbox_to_anchor=(0.5, -0.09), ncol=3, title='kerületbeosztás, amellyel mérünk', title_fontsize=7.5)
a1.text(0.99, 0.015, 'pont: becslés; vonal: 95%-os bootstrap-intervallum\n1930 előtt a 14 kerületes beosztás még nem létezett (próba a „rossz” határokkal)', transform=a1.transAxes, ha='right', fontsize=7, color='#666')
g = collections.defaultdict(lambda: [[], []])
for r in R:
    k = '/'.join(sorted(r['k'].split('/'), key=lambda z: (len(z), z)))
    g[(r['u'], k)][0].append(r['kozte']); g[(r['u'], k)][1].append(r['sajat'])
top = sorted(g.items(), key=lambda z: -len(z[1][0]))[:14]
for i, ((u, k), (a, b)) in enumerate(top):
    a2.plot([np.mean(b), np.mean(a)], [i, i], color='#bbb', lw=1.2, zorder=1)
    a2.plot(np.mean(b), i, 'o', color='#c9c9c9', ms=6, zorder=2); a2.plot(np.mean(a), i, 'o', color='#2a78d6', ms=6, zorder=3)
a2.set_yticks(range(len(top)), [f'{u} ({k}, {len(a)} év)' for (u, k), (a, b) in top], fontsize=7.5); a2.invert_yaxis(); a2.spines[['top', 'right']].set_visible(False)
a2.set_xlabel('profil-hasonlóság (0–1)'); a2.set_title('Határutcák: a két oldal egymáshoz vs a saját kerülethez', fontsize=9.5, fontweight='bold')
a2.legend(handles=[Line2D([], [], marker='o', ls='', color='#2a78d6', label='a két kerületi szakasz egymáshoz'), Line2D([], [], marker='o', ls='', color='#c9c9c9', label='egy-egy szakasz a saját kerülete 600 m-en belüli utcáihoz')], frameon=False, fontsize=7.5, loc='upper center', bbox_to_anchor=(0.3, -0.09), ncol=1)
fig.suptitle('Kerülethatárok és funkcionális mintázatok, 1906–1950', fontsize=11.5, fontweight='bold', y=0.99)
fig.text(0.5, 0.925, FORR + ' Utcaszakasz = utca × kerület, legalább 15 üzleti tétellel; 19 ágazat, Hellinger-hasonlóság.', ha='center', fontsize=7, color='#666')
plt.subplots_adjust(left=0.08, right=0.99, top=0.85, bottom=0.2, wspace=0.75)
fig.savefig(IMG + '200_abra3_kerulethatarok.png', dpi=170); fig.savefig(IMG + '200_abra3_kerulethatarok.pdf'); plt.close(fig)
# ---------- 4. ipar–közlekedés esélyhányadosok ----------
G = json.load(open('200g_ipar_kozlekedes.json')); EV = sorted(G, key=int)
SOR = ['Közlekedés, szállítás', 'Fa- és bútoripar', 'Élelmiszer', 'Gép-, vas-, fémipar', 'Vegyipar', 'Textil, ruházat', 'Nagy- és vegyes kereskedelem', 'Építőipar, építőanyag', 'Nyersanyag, energia, mezőgazd.', 'Pénzügy, jog, irodák']
Mx = np.full((len(SOR), len(EV)), np.nan); SIG = np.zeros_like(Mx, bool)
for j, e in enumerate(EV):
    for i, s in enumerate(SOR):
        if s in G[e]: o, lo, hi = G[e][s]['teher']; Mx[i, j] = o; SIG[i, j] = lo > 1 or hi < 1
cm = LinearSegmentedColormap.from_list('d', ['#2c6aa0', '#7fb0d6', '#f0efec', '#e8935a', '#b8501f'])
fig, ax = plt.subplots(figsize=(10.4, 6.0))
im = ax.imshow(np.log2(Mx), cmap=cm, vmin=-1.1, vmax=1.1, aspect='auto')
for i in range(len(SOR)):
    for j in range(len(EV)):
        if np.isnan(Mx[i, j]): continue
        ax.text(j, i, f'{Mx[i, j]:.2f}'.replace('.', ','), ha='center', va='center', fontsize=7.5, color=('#fff' if abs(np.log2(Mx[i, j])) > 0.65 else '#111') if SIG[i, j] else ('#e8e8e8' if abs(np.log2(Mx[i, j])) > 0.65 else '#8a8a8a'), fontweight='bold' if SIG[i, j] else 'normal', fontstyle='normal' if SIG[i, j] else 'italic')
ax.set_xticks(range(len(EV)), EV); ax.set_yticks(range(len(SOR)), SOR); ax.tick_params(length=0)
for sp in ax.spines.values(): sp.set_visible(False)
cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02, ticks=[-1, -0.5, 0, 0.5, 1]); cb.ax.set_yticklabels(['0,5', '0,71', '1', '1,41', '2']); cb.outline.set_visible(False)
cb.set_label('esélyhányados a teherpályaudvar-távolság felezésére', fontsize=8)
fig.suptitle('Ágazatok és teherforgalmi csomópontok, 1906–1950', fontsize=11.5, fontweight='bold', y=0.99)
fig.text(0.5, 0.895, FORR + ' Logisztikus modell üzleti tételekre; kontroll: távolság a Deák tértől, a Dunától, a személypályaudvaroktól és a kikötőktől.\n'
         'Félkövér: a 95%-os, 500 m-es cellákra blokkolt bootstrap-intervallum nem tartalmazza az 1-et (dőlt: nem szignifikáns). 1950: csak a régi városterület (I–XIV. kerület).', ha='center', fontsize=7, color='#666')
plt.subplots_adjust(left=0.22, right=0.9, top=0.84, bottom=0.06)
fig.savefig(IMG + '200_abra4_agazatok_teherpalyaudvarok.png', dpi=170); fig.savefig(IMG + '200_abra4_agazatok_teherpalyaudvarok.pdf'); plt.close(fig)
# ---------- 5. térkép: csomópontok és ipari tételek, 1929 vs 1947 ----------
T = pickle.load(open('tetelek.pkl', 'rb')); H = json.load(open('200f_csomopontok.json'))
fig, axs = plt.subplots(1, 2, figsize=(12.4, 6.9))
GR = [([11], '#e34948', 'közlekedés, szállítás'), ([10], '#1baf7a', 'fa- és bútoripar'), ([1], '#6250d6', 'gép-, vas-, fémipar')]
for ax, ev in zip(axs, [1929, 1947]):
    alap(ax)
    for ag, c, n in GR:
        P = np.array([(d['lon'], d['lat']) for d in T[ev] if d['a'] in ag])
        ax.scatter(P[:, 0], P[:, 1], s=2.2, color=c, alpha=0.55, lw=0, zorder=4, label=n)
    for h in H:
        if h['csoport'] == 'kikoto' and h['kezdet'] > ev: continue
        mk = {'teher': ('s', '#111'), 'szemely': ('o', '#fff'), 'kikoto': ('D', '#2a78d6')}[h['csoport']]
        ax.scatter(h['lon'], h['lat'], marker=mk[0], s=46, facecolor=mk[1], edgecolor='#111', lw=0.9, zorder=6)
    ax.set_title(str(ev), fontsize=10.5, fontweight='bold')
hh = [Line2D([], [], marker='o', ls='', ms=5, color=c, label=n) for _, c, n in GR] + [Line2D([], [], marker='s', ls='', ms=7, mfc='#111', mec='#111', label='teherforgalmi csomópont'),
      Line2D([], [], marker='o', ls='', ms=7, mfc='#fff', mec='#111', label='személyforgalmi fejpályaudvar'), Line2D([], [], marker='D', ls='', ms=6, mfc='#2a78d6', mec='#111', label='kikötő (Szabadkikötő 1928-tól)')]
fig.legend(handles=hh, loc='lower center', ncol=6, frameon=False, fontsize=8)
fig.suptitle('Ipari és szállítási előfizetők a vasúti és vízi csomópontok körül, 1929 és 1947', fontsize=11.5, fontweight='bold', y=0.985)
fig.text(0.5, 0.94, FORR + ' Csomópontok helye: Wikidata (mai állomáshelyek). Kerülethatár: 1936.', ha='center', fontsize=7, color='#666')
plt.subplots_adjust(left=0.01, right=0.99, top=0.9, bottom=0.07, wspace=0.02)
fig.savefig(IMG + '200_abra5_csomopontok_terkep.png', dpi=170); fig.savefig(IMG + '200_abra5_csomopontok_terkep.pdf'); plt.close(fig)
print('ok')
