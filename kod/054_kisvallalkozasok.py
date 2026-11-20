# 054 – kisvállalkozás-csoportok a nagyvállalatok körül: térbeli, ágazati és személyes kapcsolódás
import sys, re, json, math, collections, sqlite3, unicodedata
sys.path.insert(0, '/home/claude/work/geo')
import match_osm as M
import pandas as pd, numpy as np, geopandas as gpd, networkx as nx
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import textwrap
OUT = '/home/claude/work/ing/abrak/'; CRED = '© 2026 Ferenczi László, CC BY 4.0'; ST = {}
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9})
con = sqlite3.connect('/home/claude/work/ing/048_hallo_budapest_1929-1933.gpkg')
T = pd.read_sql("select tetel_id,forras_id,tipus,nev,jelleg,kerulet,utca,hazszam,elofizeto_tipus,agazat,rovatok,lat,lon,geo_pontossag from tetel", con)
SZ = T[(T.forras_id == 'TK1929SZ') & T.lat.notna()].copy()
txt = (SZ.nev.fillna('') + ' ' + SZ.jelleg.fillna('')).str.lower()
CORP = r'r\.?\s?-?t\.|\brt\b|részvénytársaság|r\.-t|\bkft|bank\b|takarékpénztár|szövetkezet|társaság|\bbt\b|és tsa|és társa'
PLANT = r'gyár|gyar\b|művek|müvek|malom|serfőz|hajógyár|öntöde|téglagyár|cementgyár|fűrésztelep|gőzfűrész|szeszgyár|vágóhíd|telep\b|üzem'
IND = ['Gép-, vas- és fémipar', 'Építőipar, építőanyag', 'Textil, ruházat, divat', 'Élelmiszeripar és -kereskedelem', 'Vegyipar, olaj, festék', 'Fa- és bútoripar', 'Elektromos ipar, rádió, telefon', 'Bőr- és cipőipar', 'Papír, nyomda, sajtó, könyv', 'Közlekedés, jármű, szállítás']
SZ['corp'] = txt.str.contains(CORP); SZ['plant'] = txt.str.contains(PLANT)
anch = SZ[SZ.corp & SZ.plant & SZ.agazat.isin(IND) & ~SZ.kerulet.isin(['IV', 'V'])].copy()
anch['k'] = anch.lat.round(4).astype(str) + anch.lon.round(4).astype(str)
anch = anch.drop_duplicates('k')
small = SZ[~SZ.corp & ~SZ.plant & (SZ.agazat != '')].copy()
g = lambda d: gpd.GeoDataFrame(d, geometry=gpd.points_from_xy(d.lon, d.lat), crs=4326).to_crs(23700)
A = g(anch); S = g(small)
ax_ = np.c_[A.geometry.x, A.geometry.y]; sx = np.c_[S.geometry.x, S.geometry.y]
dens = cKDTree(sx).query_ball_point(np.c_[A.geometry.x, A.geometry.y], 400, return_length=True)
A['suru'] = dens; A['tipus'] = np.where(dens >= 150, 'belső (székhely, raktár, képviselet)', 'külső (telep, üzem)')
ST['horgony_tipus'] = A.tipus.value_counts().to_dict()
MODE = sys.argv[1] if len(sys.argv) > 1 else 'osszes'
if MODE == 'kulso': A = A[A.tipus.str.startswith('külső')].copy()
if MODE == 'belso': A = A[A.tipus.str.startswith('belső')].copy()
ax_ = np.c_[A.geometry.x, A.geometry.y]
ST['horgony'] = len(A); ST['kisvallalkozas'] = len(S); ST['horgony_agazat'] = A.agazat.value_counts().to_dict()
R1, R2 = 400, 1500
# (1) horgony-ágazat × kisvállalkozás-ágazat: belső kör vs gyűrű
rows = []
for ag in IND:
    a = A[A.agazat == ag]
    if len(a) < 4: continue
    tr = cKDTree(np.c_[a.geometry.x, a.geometry.y]); d, _ = tr.query(sx, k=1)
    inner = d <= R1; ring = (d > R1) & (d <= R2)
    p0 = inner.sum() / max(inner.sum() + ring.sum(), 1)
    for sag, sub in S.groupby('agazat'):
        idx = S.index.get_indexer(sub.index); k = int(inner[idx].sum()); n = int(k + ring[idx].sum())
        if n < 15: continue
        lift = (k / n) / p0; z = (k - n * p0) / math.sqrt(n * p0 * (1 - p0))
        rows.append(dict(horgony=ag, horgony_n=len(a), kis_agazat=sag, belso=k, gyuru=n - k, lift=round(lift, 2), z=round(z, 1)))
MX = pd.DataFrame(rows); ST['horgony_x_agazat'] = MX.to_dict('records')
# rovatszint: a legerősebb párok
rr = []
S['rovat1'] = S.rovatok.fillna('').str.split(' \\| ').str[0]
for ag in IND:
    a = A[A.agazat == ag]
    if len(a) < 5: continue
    tr = cKDTree(np.c_[a.geometry.x, a.geometry.y]); d, _ = tr.query(sx, k=1)
    inner = d <= R1; ring = (d > R1) & (d <= R2); p0 = inner.sum() / (inner.sum() + ring.sum())
    for rv, sub in S.groupby('rovat1'):
        if not rv: continue
        idx = S.index.get_indexer(sub.index); k = int(inner[idx].sum()); n = int(k + ring[idx].sum())
        if n < 15: continue
        z = (k - n * p0) / math.sqrt(n * p0 * (1 - p0))
        rr.append(dict(horgony=ag, rovat=rv, belso=k, n=n, lift=round((k / n) / p0, 2), z=round(z, 1)))
RR = pd.DataFrame(rr).sort_values('z', ascending=False)
ST['rovat_top'] = RR[RR.belso >= 8].head(40).to_dict('records')
# (2) horgonyonkénti konstellációk: a 400 m-en belüli kisvállalkozások profilja
tr_s = cKDTree(sx); cnt = []
city = S.agazat.value_counts(normalize=True)
for i, r in enumerate(A.itertuples()):
    ids = tr_s.query_ball_point(ax_[i], R1)
    if len(ids) < 25: continue
    sub = S.iloc[ids]; sh = sub.agazat.value_counts(normalize=True)
    same = sh.get(r.agazat, 0) / city.get(r.agazat, 1e-9)
    cnt.append(dict(nev=r.nev, agazat=r.agazat, kerulet=r.kerulet, n400=len(ids), azonos_agazat_lq=round(float(same), 2), x=ax_[i][0], y=ax_[i][1], lat=r.lat, lon=r.lon))
CN = pd.DataFrame(cnt).sort_values('azonos_agazat_lq', ascending=False)
ST['konstellaciok_top'] = CN.drop(columns=['x', 'y']).head(20).to_dict('records')
# (3) házszint: kisvállalkozások cégtulajdonú házakban
Rh = pd.DataFrame(json.load(open('/home/claude/work/ing/ing1933_geo.json'))); Rh = Rh[Rh.tetel_tipus == 'ingatlan']
src = open('/home/claude/work/ing/048_adatbazis.py', encoding='utf-8').read()
ns = {}; exec("import re,json\n" + src[src.index("UIX ="):src.index("for r in R:\n    hs")], ns); cs = ns['clean_street']
addr = {}
for r in Rh.itertuples():
    for n in [int(x) for x in re.findall(r'\d+', r.hazszam or '')][:3]: addr.setdefault((r.kerulet, M.nkey(cs(r.utca)), n), r.haz_id)
def hid(r):
    m = re.match(r'\d+', str(r.hazszam or ''))
    return addr.get((r.kerulet, M.nkey(cs(r.utca)), int(m.group()))) if m and r.utca else None
small['haz_id'] = [hid(r) for r in small.itertuples()]
Hi = Rh.set_index('haz_id')
sm = small.dropna(subset=['haz_id']).copy(); sm['tul'] = sm.haz_id.map(Hi.tulajdonos_tipus); sm['tulnev'] = sm.haz_id.map(Hi.tulajdonos_nev)
ST['kis_hazhoz_kotve'] = len(sm); ST['kis_cegtulajdonu_hazban'] = int((sm.tul == 'ceg').sum())
rng = np.random.default_rng(54)
obs = sm.groupby('agazat').apply(lambda d: (d.tul == 'ceg').mean(), include_groups=False)
sims = []
for _ in range(1000):
    s2 = sm.copy()
    for k, idx in s2.groupby('kerulet').groups.items(): s2.loc[idx, 'tul'] = rng.permutation(s2.loc[idx, 'tul'].values)
    sims.append(s2.groupby('agazat').apply(lambda d: (d.tul == 'ceg').mean(), include_groups=False))
SS = pd.DataFrame(sims)
HZ = pd.DataFrame(dict(n=sm.agazat.value_counts(), arany=obs, vart=SS.mean(), z=(obs - SS.mean()) / SS.std().replace(0, 1))).dropna()
HZ['lift'] = HZ.arany / HZ.vart
ST['cegtulajdonu_haz_agazat'] = HZ.round(3).reset_index().rename(columns={'index': 'agazat'}).to_dict('records')
landl = sm[sm.tul == 'ceg'].groupby('tulnev').agg(kis=('tetel_id', 'size'), agazatok=('agazat', lambda s: ', '.join(s.value_counts().head(3).index))).sort_values('kis', ascending=False)
ST['cegtulajdonos_haziurak_top'] = landl.head(15).reset_index().to_dict('records')
# (4) személyes: nagy cég – kis cég a közös cégjegyzőkön keresztül
G = nx.read_graphml('/home/claude/work/ing/051_elithalo.graphml')
BIGRE = re.compile(r'\b(Rt|rt|R\.-T|Bank|Takarékpénztár|Részvénytársaság|Vállalat)\b|gyár|Művek|művek')
def big(n): return bool(BIGRE.search(G.nodes[n]['label']))
sat = collections.defaultdict(set); pairs = 0
for p in G:
    if not p.startswith('P:'): continue
    fs = [f for f in G[p] if f.startswith('F:')]
    bs = [f for f in fs if big(f)]; ss = [f for f in fs if not big(f)]
    for b in bs:
        for s in ss: sat[b].add(s); pairs += 1
ST['szemelyes'] = dict(ceg=sum(1 for n in G if n.startswith('F:')), nagy=sum(1 for n in G if n.startswith('F:') and big(n)), nagy_kis_par=pairs,
                       nagy_kis_szatellittel=len(sat), top=[(G.nodes[b]['label'][:60], len(s)) for b, s in sorted(sat.items(), key=lambda x: -len(x[1]))[:10]])
json.dump(ST, open(f'/home/claude/work/ing/054_stat_{MODE}.json', 'w'), ensure_ascii=False, indent=1, default=str)

# ---- ábrák ----
# 1. hőtérkép
P = MX.pivot(index='horgony', columns='kis_agazat', values='z'); L = MX.pivot(index='horgony', columns='kis_agazat', values='lift')
P = P.loc[[a for a in IND if a in P.index]]; cols = [c for c in P.columns if MX[MX.kis_agazat == c].belso.sum() >= 40]; P = P[cols]; L = L.loc[P.index, cols]
fig, ax = plt.subplots(figsize=(12, 5.4))
im = ax.imshow(P.clip(-6, 6).values, cmap='RdBu_r', vmin=-6, vmax=6, aspect='auto')
ax.set_yticks(range(len(P))); ax.set_yticklabels([f"{a} ({int(MX[MX.horgony == a].horgony_n.iloc[0])})" for a in P.index], fontsize=8)
ax.set_xticks(range(len(cols))); ax.set_xticklabels([textwrap.fill(c, 18) for c in cols], rotation=60, ha='right', rotation_mode='anchor', fontsize=7)
for i in range(P.shape[0]):
    for j in range(P.shape[1]):
        v = P.iloc[i, j]
        if v == v and abs(v) >= 2: ax.text(j, i, f'{L.iloc[i, j]:.1f}', ha='center', va='center', fontsize=6.5, color='white' if abs(v) > 4.5 else '#222')
cb = fig.colorbar(im, ax=ax, fraction=0.02, pad=0.01); cb.set_label('z (400 m-es kör vs. 400–1500 m-es gyűrű)')
ax.set_title(({'kulso':'Milyen kisvállalkozások sűrűsödnek a külső nagyüzemek, telepek körül?','belso':'Milyen kisvállalkozások sűrűsödnek a nagyvállalatok belső székhelyei, raktárai körül?','osszes':'Kisvállalkozások a nagyvállalati telephelyek körül'}[MODE]) + '\nSorok: a nagyvállalat ágazata (db) · oszlopok: a kisvállalkozás ágazata', loc='left', fontsize=10.5)
fig.text(0.01, 0.005, f'Felirat: lift, ahol |z| ≥ 2. { {'kulso':'Külső telepek, üzemek','belso':'Belső székhelyek, raktárak, képviseletek','osszes':'Minden nagyvállalati telephely'}[MODE] }: rt. + gyár/művek/malom stb., IV–V. ker. nélkül (n={len(A)}). Kisvállalkozás: nem társas forma (n={len(S)}). Szaknévsor 1929. 054. {CRED}', fontsize=6.3, color='#777')
fig.tight_layout(); fig.savefig(OUT + f'054_abra1_nagyuzem_kornyezet_{MODE}.png', dpi=200); plt.close(fig)
# 2. konstellációk: 6 kiemelkedő horgony
MAK = {'Gép-, vas- és fémipar': '#e15759', 'Építőipar, építőanyag': '#f28e2b', 'Fa- és bútoripar': '#b07aa1', 'Közlekedés, jármű, szállítás': '#4e79a7', 'Élelmiszeripar és -kereskedelem': '#59a14f',
       'Textil, ruházat, divat': '#76b7b2', 'Kereskedelem (vegyes, nagy-, bizományi)': '#edc948', 'Vegyipar, olaj, festék': '#9c755f'}
pick = []
for r in CN.sort_values(['azonos_agazat_lq', 'n400'], ascending=False).itertuples():
    if all(math.hypot(r.x - q.x, r.y - q.y) > 1500 for q in pick) and r.n400 >= 30: pick.append(r)
    if len(pick) == 6: break
fig, axs = plt.subplots(2, 3, figsize=(13, 8.8))
for axx, r in zip(axs.flat, pick):
    ids = tr_s.query_ball_point([r.x, r.y], 700); sub = S.iloc[ids]
    for ag, d in sub.groupby('agazat'):
        axx.scatter(d.geometry.x - r.x, d.geometry.y - r.y, s=9, color=MAK.get(ag, '#cfcfcf'), alpha=.85, lw=0)
    axx.add_patch(plt.Circle((0, 0), R1, fill=False, ls='--', lw=.8, color='#555'))
    axx.scatter([0], [0], marker='*', s=260, color=MAK.get(r.agazat, '#333'), edgecolor='black', lw=.8, zorder=5)
    nm = re.sub(r'\s+', ' ', r.nev).strip(); nm = textwrap.fill(nm[:70], 38)
    axx.set_title(f'{nm}\n{r.kerulet}. ker. · {r.n400} kisvállalkozás 400 m-en belül · azonos ágazat LQ {r.azonos_agazat_lq}', fontsize=7.5, loc='left')
    axx.set_xlim(-720, 720); axx.set_ylim(-720, 720); axx.set_aspect('equal'); axx.set_xticks([]); axx.set_yticks([])
    for s_ in axx.spines.values(): s_.set_color('#ddd')
fig.legend([Line2D([0], [0], marker='o', color='w', markerfacecolor=c, ms=7) for c in MAK.values()] + [Line2D([0], [0], marker='o', color='w', markerfacecolor='#cfcfcf', ms=7), Line2D([0], [0], marker='*', color='w', markerfacecolor='#999', markeredgecolor='k', ms=13)],
           list(MAK.keys()) + ['egyéb ágazat', 'nagyüzem'], loc='lower center', bbox_to_anchor=(0.5, 0.018), ncol=5, frameon=False, fontsize=7.5)
fig.suptitle('Kisvállalkozás-konstellációk hat nagyüzem körül (700 m-es kivágat, szaggatott kör: 400 m)', x=0.01, ha='left', fontsize=12)
fig.text(0.01, 0.005, f'Kiválasztás: a nagyüzem saját ágazatában a legerősebb helyi tömörülés (LQ), legalább 30 kisvállalkozással, egymástól 1,5 km-re. Szaknévsor 1929. 054. {CRED}', fontsize=6.3, color='#777')
fig.tight_layout(rect=(0, 0.09, 1, 0.95)); fig.savefig(OUT + '054_abra2_konstellaciok.png', dpi=200); plt.close(fig)
# 3. cégtulajdonú házak kisbérlői
h = HZ[HZ.n >= 60].sort_values('lift')
fig, ax = plt.subplots(figsize=(7.5, 0.33 * len(h) + 1.4))
ax.barh(h.index, h.lift, color=['#2b8cbe' if z >= 2 else ('#d95f02' if z <= -2 else '#bbb') for z in h.z], height=.6); ax.axvline(1, color='#333', lw=.8)
for i, (l, a, n) in enumerate(zip(h.lift, h.arany, h.n)): ax.text(l + .02, i, f'{l:.2f} ({100*a:.0f}%, n={int(n)})', va='center', fontsize=7)
ax.set_xlabel('lift: arány cégtulajdonú házban ÷ kerületen belüli véletlen várható érték')
ax.set_title('Mely kisvállalkozások béreltek cégtulajdonú házban?', loc='left', fontsize=10.5)
for s_ in ['top', 'right']: ax.spines[s_].set_visible(False)
fig.text(0.01, 0.005, f'Kék: z ≥ 2, narancs: z ≤ −2. Szaknévsor 1929 × ingatlan-címtár 1933, n={len(sm)}. 054. {CRED}', fontsize=6.3, color='#777')
fig.tight_layout(); fig.savefig(OUT + '054_abra3_cegtulajdonu_hazak.png', dpi=200); plt.close(fig)
print(json.dumps({k: ST[k] for k in ['horgony', 'kisvallalkozas', 'kis_hazhoz_kotve', 'kis_cegtulajdonu_hazban', 'szemelyes']}, ensure_ascii=False, default=str))
print(MX[MX.z.abs() >= 3].sort_values('z', ascending=False).to_string())
print(pd.DataFrame(ST['rovat_top']).head(25).to_string())
print(CN.drop(columns=['x', 'y', 'lat', 'lon']).head(12).to_string())
print(HZ.sort_values('lift').round(2).to_string()); print(landl.head(10).to_string())
