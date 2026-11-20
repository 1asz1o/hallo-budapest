# 048 – háztulajdonosi réteg: összesítő elemzések és ábrák
import json, collections, sqlite3, math, random
import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, geopandas as gpd
OUT = '/home/claude/work/ing/abrak/'; import os; os.makedirs(OUT, exist_ok=True)
R = pd.DataFrame(json.load(open('/home/claude/work/ing/ing1933_geo.json')))
I = R[R.tetel_tipus == 'ingatlan'].copy()
ROM = ['I','II','III','IV','V','VI','VII','VIII','IX','X']
TL = {'maganszemely':'magánszemély','hazaspar':'házaspár','tulajdonostarsak':'tulajdonostársak','hagyatek':'hagyaték/örökösök','ceg':'cég','egyesulet':'egyesület, intézmény','egyhazi':'egyházi','fovaros':'főváros','allam':'állam'}
st = {}
# 1. tulajdonostípus kerületenként
ct = pd.crosstab(I.kerulet, I.tulajdonos_tipus, normalize='index').reindex(ROM) * 100
st['tipus_kerulet_szazalek'] = ct.round(1).to_dict()
# 2. helyben lakó tulajdonos (u. o.) – csak magán/házaspár/társak, beépített telkek
P = I[I.tulajdonos_tipus.isin(['maganszemely','hazaspar','tulajdonostarsak','hagyatek'])]
Pb = P[P.rendeltetes != 'telek']
uo = (Pb.tulajdonos_lakcim == 'ugyanott').groupby(Pb.kerulet).mean().reindex(ROM) * 100
st['helyben_lako_szazalek'] = uo.round(1).to_dict()
# 3. bérjövedelem (amb+akb) – beépített ingatlanok
I['ber'] = I.amb_pengo.fillna(0) + I.akb_pengo.fillna(0)
B = I[I.ber > 0]
st['berjovedelem_median_kerulet'] = B.groupby('kerulet').ber.median().reindex(ROM).round(0).to_dict()
st['berjovedelem_median_tipus'] = B.groupby('tulajdonos_tipus').ber.median().round(0).to_dict()
st['emelet_median_kerulet'] = I.groupby('kerulet').emelet.median().reindex(ROM).to_dict()
st['no_tulajdonos_szazalek_magan'] = round(100 * P.no.mean(), 1)
st['tobb_ingatlan'] = None
# több ingatlanos tulajdonosok
own = P[P.szemely_kulcs.notna()].groupby('szemely_kulcs').size()
st['tulajdonos_kulcs_db'] = int(own.size); st['ket_vagy_tobb_ingatlan'] = int((own >= 2).sum()); st['ot_vagy_tobb'] = int((own >= 5).sum())
top = P[P.szemely_kulcs.isin(own[own >= 6].index)].groupby('szemely_kulcs').agg(n=('haz_id','size'), nev=('tulajdonos_nev','first'), ker=('kerulet', lambda s: ','.join(sorted(set(s), key=ROM.index)))).sort_values('n', ascending=False)
st['legtobb_ingatlan_nevkulcs'] = top.head(15).reset_index().to_dict('records')
# 4. ágazatok a telefonkönyvben azonosított háztulajdonosok között
con = sqlite3.connect('/home/claude/work/ing/048_hallo_budapest_1929-1933.gpkg')
T = pd.read_sql("select tetel_id, agazat, tipus, lakas from tetel where forras_id='TK1929B'", con)
T = T[T.tipus.isin(['fo','al'])]
L = I[(I.tetel_id_kapcsolt != '') & (I.kapcs_bizonyossag >= 0.75)]
own_t = T[T.tetel_id.isin(L.tetel_id_kapcsolt)]
base = T[T.agazat != '']
a = own_t[own_t.agazat != ''].agazat.value_counts(); b = base.agazat.value_counts()
lq = (a / a.sum()) / (b / b.sum())
tab = pd.DataFrame(dict(haztulajdonos=a, osszes=b, lq=lq)).dropna().sort_values('lq', ascending=False)
# permutációs teszt: véletlen telefonkönyvi tételekből azonos számú minta
rng = np.random.default_rng(48); n = int(a.sum()); arr = base.agazat.values; sims = []
for _ in range(2000):
    s = pd.Series(rng.choice(arr, n, replace=False)).value_counts(); sims.append(s)
S = pd.DataFrame(sims).fillna(0)
tab['z'] = [(tab.haztulajdonos[k] - S[k].mean()) / (S[k].std() or 1) for k in tab.index]
st['agazat_haztulajdonosok'] = tab.round(2).reset_index().rename(columns={'index':'agazat'}).to_dict('records')
st['agazat_minta'] = n
json.dump(st, open('/home/claude/work/ing/048_elemzes.json','w'), ensure_ascii=False, indent=1, default=lambda x: None if x != x else x)

# --- ábrák ---
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9})
COL = {'maganszemely':'#4e79a7','hazaspar':'#76b7b2','tulajdonostarsak':'#a0cbe8','hagyatek':'#bab0ac','ceg':'#f28e2b','egyesulet':'#edc948','egyhazi':'#b07aa1','fovaros':'#59a14f','allam':'#9c755f'}
ORD = list(COL)
fig, ax = plt.subplots(figsize=(8.5, 4.6))
left = np.zeros(len(ROM))
for k in ORD:
    v = ct.get(k, pd.Series(0, index=ROM)).fillna(0).values
    ax.barh(ROM, v, left=left, color=COL[k], label=TL[k], edgecolor='white', linewidth=1.5); left += v
ax.invert_yaxis(); ax.set_xlim(0, 100); ax.set_xlabel('az ingatlanok aránya (%)')
for i, k in enumerate(ROM):
    ax.text(101, i, f"{(I.kerulet==k).sum():,}".replace(',', ' '), va='center', fontsize=8, color='#555')
ax.text(101, -0.9, 'db', fontsize=8, color='#555')
ax.legend(ncol=5, fontsize=7.5, frameon=False, loc='upper center', bbox_to_anchor=(0.5, -0.13))
ax.set_title('Ki birtokolta Budapest házait? Tulajdonostípusok kerületenként, 1933', loc='left', fontsize=11)
for s in ['top','right']: ax.spines[s].set_visible(False)
fig.text(0.01, 0.005, 'Forrás: Budapesti ingatlanok címtára 1933 (FSZEK/Hungaricana); saját feldolgozás, 048. © 2026 Ferenczi László, CC BY 4.0', fontsize=6.5, color='#777')
fig.tight_layout(); fig.savefig(OUT + '048_abra1_tulajdonostipus_keruletenkent.png', dpi=200); plt.close(fig)

# 2. térkép: bérjövedelem medián 500 m-es cellákban
G = gpd.GeoDataFrame(B.dropna(subset=['lat']), geometry=gpd.points_from_xy(B.dropna(subset=['lat']).lon, B.dropna(subset=['lat']).lat), crs=4326).to_crs(23700)
G['cx'] = (G.geometry.x // 500) * 500; G['cy'] = (G.geometry.y // 500) * 500
C = G.groupby(['cx','cy']).agg(m=('ber','median'), n=('ber','size')).reset_index(); C = C[C.n >= 5]
from shapely.geometry import box
CG = gpd.GeoDataFrame(C, geometry=[box(x, y, x+500, y+500) for x, y in zip(C.cx, C.cy)], crs=23700)
fig, ax = plt.subplots(figsize=(7.5, 8))
duna = gpd.read_file('/mnt/user-data/outputs/AI_BP_TELEFON/05_geokodolas/osm/038_duna.geojson').to_crs(23700)
ker = gpd.read_file('/mnt/user-data/outputs/AI_BP_TELEFON/05_geokodolas/osm/038_keruletek_1929_becsult.geojson').to_crs(23700)
bins = [0, 2000, 5000, 10000, 20000, 40000, 1e9]; labs = ['< 2 000','2–5 ezer','5–10 ezer','10–20 ezer','20–40 ezer','> 40 ezer']
cols = ['#f1eef6','#d0d1e6','#a6bddb','#74a9cf','#2b8cbe','#045a8d']
CG['k'] = pd.cut(CG.m, bins, labels=False)
for i, c in enumerate(cols): CG[CG.k == i].plot(ax=ax, color=c, edgecolor='white', linewidth=0.4)
duna.plot(ax=ax, color='#cfe3f0', edgecolor='none', zorder=0)
ker.boundary.plot(ax=ax, color='#888', linewidth=0.5, linestyle=':')
x0, y0, x1, y1 = CG.total_bounds; ax.set_xlim(x0-500, x1+500); ax.set_ylim(y0-500, y1+500); ax.set_axis_off()
from matplotlib.patches import Patch
ax.legend([Patch(color=c) for c in cols], labs, title='évi bérjövedelem\n(medián, pengő / ingatlan)', fontsize=7.5, title_fontsize=8, loc='lower left', frameon=False)
ax.set_title('Házak bérjövedelme 500 m-es cellákban, 1933', loc='left', fontsize=11)
fig.text(0.01, 0.01, 'amb + akb (adómentes + adóköteles bérjövedelem); legalább 5 ingatlan/cella. Forrás: Budapesti ingatlanok címtára 1933; 048. © 2026 Ferenczi László, CC BY 4.0', fontsize=6.3, color='#777')
fig.tight_layout(); fig.savefig(OUT + '048_abra2_berjovedelem_cellak.png', dpi=200); plt.close(fig)

# 3. ágazati LQ
t = tab[tab.haztulajdonos >= 8].sort_values('lq')
fig, ax = plt.subplots(figsize=(7.5, 0.32 * len(t) + 1.2))
c = ['#2b8cbe' if z >= 2 else ('#d95f02' if z <= -2 else '#bbb') for z in t.z]
ax.barh(t.index, t.lq, color=c, height=0.6); ax.axvline(1, color='#333', lw=0.8)
for i, (lqv, h) in enumerate(zip(t.lq, t.haztulajdonos)): ax.text(lqv + 0.03, i, f'{lqv:.2f} (n={int(h)})', va='center', fontsize=7.5)
ax.set_xlabel('LQ: arány a háztulajdonos előfizetők között / arány az összes előfizető között')
ax.set_title('Mely ágazatok emberei voltak háztulajdonosok?', loc='left', fontsize=11)
for s in ['top','right']: ax.spines[s].set_visible(False)
fig.text(0.01, 0.005, f'Kék: z ≥ 2, narancs: z ≤ −2 (permutációs teszt, 2000 minta). Telefonkönyv 1929 × ingatlan-címtár 1933, n={n}. 048. © 2026 Ferenczi László, CC BY 4.0', fontsize=6.3, color='#777')
fig.tight_layout(); fig.savefig(OUT + '048_abra3_agazatok_haztulajdon.png', dpi=200); plt.close(fig)
print(json.dumps({k: v for k, v in st.items() if k not in ('tipus_kerulet_szazalek',)}, ensure_ascii=False, indent=0, default=str)[:4000])
