# 051 – hálózati nézőpontok: (1) tulajdonos–lakó keveredés, (2) tőkeáramlás, (3) személy–cég–ház elithálózat
import sys, re, json, math, collections, sqlite3, unicodedata
sys.path.insert(0, '/home/claude/work/geo')
import geokod as G, match_osm as M
import pandas as pd, numpy as np, networkx as nx
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import geopandas as gpd
OUT = '/home/claude/work/ing/abrak/'; ST = {}
ROM = ['I','II','III','IV','V','VI','VII','VIII','IX','X']
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
src = open('/home/claude/work/ing/048_adatbazis.py', encoding='utf-8').read()
ns = {}; exec("import re,json\n" + src[src.index("UIX ="):src.index("for r in R:\n    hs")], ns); cs = ns['clean_street']
con = sqlite3.connect('/home/claude/work/ing/048_hallo_budapest_1929-1933.gpkg')
T = pd.read_sql("select tetel_id,forras_id,tipus,nev,kerulet,utca,hazszam,agazat,lakas,elofizeto_tipus,lat,lon,geo_pontossag from tetel", con)
R = pd.DataFrame(json.load(open('/home/claude/work/ing/ing1933_geo.json')))
H = R[R.tetel_tipus == 'ingatlan'].copy(); H['ber'] = H.amb_pengo.fillna(0) + H.akb_pengo.fillna(0)
Hi = H.set_index('haz_id')
rng = np.random.default_rng(51)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9})
CRED = '© 2026 Ferenczi László, CC BY 4.0'

# ======================= (1) keveredés: személyes (lakás jellegű) vs szervezeti előfizetők =======================
B = pd.read_csv('/home/claude/work/ing/048b_berlok.csv', sep=';').merge(T[['tetel_id', 'elofizeto_tipus', 'lakas']], on='tetel_id', how='left')
B['ber'] = B.haz_id.map(Hi.ber)
def mix(df, rowcol, n=1000):
    obs = pd.crosstab(df[rowcol], df.agazat); sims = []
    for _ in range(n):
        sh = df.agazat.copy()
        for k, idx in df.groupby('kerulet').groups.items(): sh.loc[idx] = rng.permutation(df.agazat.loc[idx].values)
        sims.append(pd.crosstab(df[rowcol], sh).reindex_like(obs).fillna(0).values)
    S = np.array(sims); mu = S.mean(0); sd = S.std(0); sd[sd == 0] = 1
    return obs, pd.DataFrame(obs.values / np.where(mu == 0, np.nan, mu), index=obs.index, columns=obs.columns), pd.DataFrame((obs.values - mu) / sd, index=obs.index, columns=obs.columns)
res1 = {}
for lab, sub in [('szemelyes', B[B.elofizeto_tipus == 'szemely']), ('szervezeti', B[B.elofizeto_tipus == 'szervezet'])]:
    s = sub[sub.ber > 0].copy()
    s['otod'] = pd.qcut(s.ber.rank(method='first'), 5, labels=['Q1', 'Q2', 'Q3', 'Q4', 'Q5'])
    obs, L, Z = mix(s, 'otod')
    res1[lab] = dict(n=len(s), lift=L.round(2).T.to_dict(), z=Z.round(1).T.to_dict(), obs=obs.T.to_dict())
ST['keveredes_berotod'] = res1
# ábra: z-hőtérkép, személyes előfizetők
zs = pd.DataFrame(res1['szemelyes']['z']); ob = pd.DataFrame(res1['szemelyes']['obs'])
keep = ob.sum(axis=1) >= 60; zs = zs[keep]; ls = pd.DataFrame(res1['szemelyes']['lift'])[keep]
zs = zs.loc[(ls['Q5'] - ls['Q1']).sort_values().index]
fig, ax = plt.subplots(figsize=(7.2, 0.33 * len(zs) + 1.6))
im = ax.imshow(zs.clip(-8, 8).values, cmap='RdBu_r', vmin=-8, vmax=8, aspect='auto')
ax.set_xticks(range(5)); ax.set_xticklabels(['legalsó\nötöd', '2.', '3.', '4.', 'legfelső\nötöd'])
ax.set_yticks(range(len(zs))); ax.set_yticklabels(zs.index)
for i in range(zs.shape[0]):
    for j in range(5):
        v = ls.loc[zs.index[i]].iloc[j]; ax.text(j, i, f'{v:.2f}', ha='center', va='center', fontsize=7, color='white' if abs(zs.iloc[i, j]) > 5 else '#222')
cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02); cb.set_label('z (kerületen belüli permutáció)')
ax.set_title('Ki lakott drága és olcsó házakban?\nSzemélyes előfizetők a ház bérjövedelem-ötöde szerint', loc='left', fontsize=10)
fig.text(0.01, 0.005, f"Cellák: lift (megfigyelt ÷ várt). n={res1['szemelyes']['n']}. Telefonkönyv 1929 × ingatlan-címtár 1933. 051. {CRED}", fontsize=6.3, color='#777')
fig.tight_layout(); fig.savefig(OUT + '051_abra1_lakok_berotod.png', dpi=200); plt.close(fig)

# ======================= (2) tőkeáramlás: tulajdonos lakóhelye → ingatlan =======================
streets_by_ker = {}
def addr_geocode(s):
    s = (s or '').strip(' .,')
    if not s: return None
    if re.search(r'\b(m\.|megye|vm|Wien|Bécs|Berlin|Prága|London|Paris|Páris|Zürich|München|Amerika|New York|Graz|Szeged|Debrecen|Pécs|Győr|Miskolc)\b', s) or re.search(r',\s*[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]+\s*$', s) and not re.search(r'\d', s):
        return ('kulso', None, None)
    m = re.match(r'^(.*?\D)\s*(\d+)', s)
    if not m: return None
    u, h = m.group(1).strip(' ,'), m.group(2)
    hits = []
    for k in ROM:
        key = (k, M.nkey(cs(u)))
        if key not in streets_by_ker:
            b, yr, ip = G.resolve(k, '', cs(u)); streets_by_ker[key] = b
        if streets_by_ker[key]: hits.append(k)
    if len(hits) != 1: return ('tobbertelmu' if hits else 'ismeretlen', None, None)
    k = hits[0]; _, sk, how, _ = streets_by_ker[(k, M.nkey(cs(u)))]
    pts = G.street_pts(sk, M.ALLOW.get(k)); hs = M.hsz(h)
    hit = [x for x in pts if x[3] == hs] or ([min([x for x in pts if x[3].isdigit()], key=lambda x: abs(int(x[3]) - int(hs)))] if hs and any(x[3].isdigit() for x in pts) else [])
    if not hit: return ('utca_nincs_pont', None, None)
    return (k, hit[0][0], hit[0][1])
Tl = T.set_index('tetel_id')
rows = []; cache = {}
for r in H.itertuples():
    if r.tulajdonos_tipus not in ('maganszemely', 'hazaspar', 'tulajdonostarsak', 'hagyatek') or r.lat != r.lat: continue
    if r.tulajdonos_lakcim == 'ugyanott':
        rows.append((r.haz_id, r.kerulet, r.lat, r.lon, r.kerulet, r.lat, r.lon, 'helyben', r.ber, r.rendeltetes, r.tulajdonos_tipus)); continue
    o = None
    if r.tetel_id_kapcsolt and r.kapcs_bizonyossag and r.kapcs_bizonyossag >= 0.75 and 'lakcim' in (r.kapcs_modszer or ''):
        t = Tl.loc[r.tetel_id_kapcsolt]
        if t.lat == t.lat and t.kerulet in ROM: o = (t.kerulet, t.lat, t.lon)
    if o is None:
        if r.tulajdonos_lakcim not in cache: cache[r.tulajdonos_lakcim] = addr_geocode(r.tulajdonos_lakcim)
        g = cache[r.tulajdonos_lakcim]
        if g is None: continue
        if g[0] == 'kulso': rows.append((r.haz_id, 'kulso', None, None, r.kerulet, r.lat, r.lon, 'videk_kulfold', r.ber, r.rendeltetes, r.tulajdonos_tipus)); continue
        if g[1] is None: continue
        o = g
    rows.append((r.haz_id, o[0], o[1], o[2], r.kerulet, r.lat, r.lon, 'mashol_bp', r.ber, r.rendeltetes, r.tulajdonos_tipus))
F = pd.DataFrame(rows, columns=['haz_id', 'honnan', 'olat', 'olon', 'hova', 'dlat', 'dlon', 'tipus', 'ber', 'rendeltetes', 'tul_tipus'])
def km(a, b, c, d): return math.hypot((c - a) * 111.32, (d - b) * 111.32 * math.cos(math.radians(47.5)))
F['tav_km'] = [km(a, b, c, d) if a == a and a is not None else None for a, b, c, d in zip(F.olat, F.olon, F.dlat, F.dlon)]
priv = H[H.tulajdonos_tipus.isin(['maganszemely', 'hazaspar', 'tulajdonostarsak', 'hagyatek'])]
ST['tokearamlas'] = dict(magan_ingatlan=len(priv), helyben=int((F.tipus == 'helyben').sum()), mashol_bp_lokalizalt=int((F.tipus == 'mashol_bp').sum()),
                         videk_kulfold=int((F.tipus == 'videk_kulfold').sum()), lakcim_nem_lokalizalhato=len(priv) - len(F),
                         geokod_kimenet=dict(collections.Counter(v[0] if v else 'ures' for v in cache.values())))
A = F[F.tipus == 'mashol_bp']
od = pd.crosstab(A.honnan, A.hova).reindex(index=ROM, columns=ROM).fillna(0).astype(int)
odb = A.pivot_table(index='honnan', columns='hova', values='ber', aggfunc='sum').reindex(index=ROM, columns=ROM).fillna(0)
out_ = od.sum(axis=1) - np.diag(od); in_ = od.sum(axis=0) - np.diag(od)
ST['tokearamlas']['od_db'] = od.to_dict(); ST['tokearamlas']['ki_db'] = out_.to_dict(); ST['tokearamlas']['be_db'] = in_.to_dict()
ST['tokearamlas']['netto_db'] = (out_ - in_).to_dict()
ST['tokearamlas']['netto_ber_pengo'] = ((odb.sum(axis=1) - np.diag(odb)) - (odb.sum(axis=0) - np.diag(odb))).round(0).to_dict()
ST['tokearamlas']['kerulete_belul_arany'] = round(float(np.trace(od) / od.values.sum()), 3)
ST['tokearamlas']['tav_median_km'] = round(float(A.tav_km.median()), 2)
# távolság bérötöd szerint, villák
A2 = A.copy(); A2['villa'] = A2.rendeltetes.isin(['villa', 'családi villa', 'bérvilla', 'családi ház'])
ST['tokearamlas']['tav_median_villa_vs_egyeb'] = A2.groupby('villa').tav_km.median().round(2).to_dict()
vill = F[F.rendeltetes.isin(['villa', 'családi villa', 'bérvilla', 'családi ház'])]
ST['tokearamlas']['villa_lakotipus'] = vill.tipus.value_counts().to_dict()
vA = A2[A2.villa]
ST['tokearamlas']['villa_masodlakas_od'] = pd.crosstab(vA.honnan, vA.hova).reindex(index=ROM, columns=ROM).fillna(0).astype(int).to_dict()
# permutációs teszt: a kerületek közti áramlás iránya – mennyivel több a belső→külső, mint a véletlen?
inner = {'IV', 'V', 'VI', 'VII', 'VIII', 'IX'}; outer = {'I', 'II', 'III', 'X'}
def io(df): return int(((df.honnan.isin(inner)) & (df.hova.isin(outer))).sum()), int(((df.honnan.isin(outer)) & (df.hova.isin(inner))).sum())
obs_io = io(A); sims = []
for _ in range(2000):
    s = A.copy(); s['hova'] = rng.permutation(s.hova.values); sims.append(io(s))
sims = np.array(sims)
ST['tokearamlas']['belso_kulso'] = dict(belso_to_kulso=obs_io[0], kulso_to_belso=obs_io[1], vart_bk=round(float(sims[:, 0].mean()), 1), vart_kb=round(float(sims[:, 1].mean()), 1),
                                        z_bk=round(float((obs_io[0] - sims[:, 0].mean()) / sims[:, 0].std()), 1), z_kb=round(float((obs_io[1] - sims[:, 1].mean()) / sims[:, 1].std()), 1))
F.to_csv('/home/claude/work/ing/051_tokearamlas.csv', sep=';', index=False)
# ábra: kerületi áramlási háló (köröknél a nettó egyenleg)
ker = gpd.read_file('/mnt/user-data/outputs/AI_BP_TELEFON/05_geokodolas/osm/038_keruletek_1929_becsult.geojson')
duna = gpd.read_file('/mnt/user-data/outputs/AI_BP_TELEFON/05_geokodolas/osm/038_duna.geojson')
KC = {'I': [19.020, 47.488], 'II': [19.022, 47.518], 'III': [19.038, 47.541], 'IV': [19.054, 47.493], 'V': [19.052, 47.508], 'VI': [19.072, 47.522], 'VII': [19.090, 47.505], 'VIII': [19.077, 47.490], 'IX': [19.078, 47.474], 'X': [19.140, 47.483]}
fig, ax = plt.subplots(figsize=(7.8, 7.4))
duna.plot(ax=ax, color='#d7e7f0', edgecolor='none'); ker.boundary.plot(ax=ax, color='#aaa', lw=.5, ls=':')
mx = od.values.max()
for a in ROM:
    for b in ROM:
        if a == b: continue
        v = od.loc[a, b]
        if v < 15: continue
        x0, y0 = KC[a]; x1, y1 = KC[b]
        ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='-|>', color='#3f73aa', lw=0.4 + 5 * v / mx, alpha=.55, shrinkA=14, shrinkB=14, connectionstyle='arc3,rad=0.18', mutation_scale=8))
net = (out_ - in_)
for k in ROM:
    x, y = KC[k]; n = net[k]
    ax.scatter(x, y, s=180 + 3 * abs(n), color='#d95f02' if n > 0 else '#1b9e77', edgecolor='white', lw=1.5, zorder=5)
    ax.text(x, y, k, ha='center', va='center', fontsize=8, color='white', weight='bold', zorder=6)
    ax.text(x, y - 0.0065, f'{n:+d}', ha='center', fontsize=7.5, color='#333', zorder=6)
ax.set_xlim(18.97, 19.20); ax.set_ylim(47.45, 47.56); ax.set_axis_off()
ax.set_title('Honnan hova áramlott a háztulajdon? Tulajdonos lakóhelye → ingatlan, kerületenként', loc='left', fontsize=10)
from matplotlib.lines import Line2D
ax.legend([Line2D([0], [0], marker='o', color='w', markerfacecolor='#d95f02', ms=10), Line2D([0], [0], marker='o', color='w', markerfacecolor='#1b9e77', ms=10)],
          ['nettó „tőkeexportőr” (lakói máshol birtokolnak)', 'nettó „tőkeimportőr” (máshol lakók birtokolják)'], loc='lower left', fontsize=7.5, frameon=False)
fig.text(0.01, 0.01, f'Nyíl: legalább 15 ingatlan; vastagság ∝ ingatlanszám. n={len(A)} lokalizált, nem helyben lakó magántulajdonos. 051. {CRED}', fontsize=6.3, color='#777')
fig.tight_layout(); fig.savefig(OUT + '051_abra2_tokearamlas.png', dpi=200); plt.close(fig)

# ======================= (3) elithálózat: személy – cég – ház =======================
KR = pd.read_sql('select resztvevo_id,okirat_id,nev,ceg_nev,szerep,szemely_id,szervezet_id,tetel_id_kapcsolt,haz_id_kapcsolt from kozjegyzoi_resztvevo', con)
K = pd.read_sql("select * from kapcsolat where forras_id in ('INGC1933','BFLKJ')", con)
Gx = nx.Graph()
def pkey(n):
    n = re.sub(r'^(?:(?:özv|dr|ifj|id|néhai|kk|br|gr|v|vitéz)\.?\s+)+', '', (n or '').strip(), flags=re.I)
    n = re.split(r'\s+és\s+|,|\(|\s+dr\.?', n)[0]
    m = re.match(r"^([A-ZÁÉÍÓÖŐÚÜŰ][\w\-']{2,})\s+([A-ZÁÉÍÓÖŐÚÜŰ]\w{2,})", n)
    return fold(m.group(1)) + '|' + fold(m.group(2)) if m else None
FST = {'rt', 'r', 't', 'a', 'az', 'es', 's', 'ceg', 'kft', 'reszvenytarsasag', 'budapesti', 'mint', 'tulajdonosa', 'kepviseloje', 'cege'}
def firmkey(s):
    s = re.split(r'\s+mint\s+', s or '')[0]
    ws = [w for w in re.findall(r'[a-z0-9]+', fold(s)) if w not in FST and len(w) > 1]
    ws = [w[:-1] if len(w) > 5 and w.endswith('i') else w for w in ws]
    ws = ['terrenum' if w == 'terrenu' else w for w in ws]
    return ' '.join(sorted(set(ws)))
FIRMRE = re.compile(r'\b(Rt|rt|Bank|Társaság|Takarékpénztár|Vállalat|Egyesület|Szövetkezet|gyár|Kft|Részvénytársaság)\b')
for r in KR.itertuples():
    if FIRMRE.search(r.nev or '') and (not r.ceg_nev or r.ceg_nev == r.nev or ', a ' not in r.nev):
        if FIRMRE.search(r.nev) and not re.search(r'képviseletében|mint\s', r.nev):
            f = 'F:' + firmkey(r.nev); Gx.add_node(f, kind='ceg', label=r.nev)
            if r.haz_id_kapcsolt: pass
            continue
    m = re.match(r'^(.*?),\s*a\s+(.+?)\s+képviseletében', r.nev or '')
    if m: r = r._replace(nev=m.group(1), ceg_nev=m.group(2))
    p = 'P:' + (pkey(r.nev) or r.resztvevo_id)
    Gx.add_node(p, kind='szemely', label=r.nev)
    if r.ceg_nev:
        f = 'F:' + firmkey(r.ceg_nev); Gx.add_node(f, kind='ceg', label=r.ceg_nev); Gx.add_edge(p, f, rel='kepviseli')
    if r.haz_id_kapcsolt:
        h = 'H:' + r.haz_id_kapcsolt; Gx.add_node(h, kind='haz', label=f"{Hi.kerulet.get(r.haz_id_kapcsolt,'')}. {Hi.utca.get(r.haz_id_kapcsolt,'')} {Hi.hazszam.get(r.haz_id_kapcsolt,'')}"); Gx.add_edge(p, h, rel='tulajdonosa')
# a résztvevők további házai (azonos ritka névkulcs) és a cégek házai
own = H[H.szemely_kulcs.notna()].groupby('szemely_kulcs').haz_id.apply(list)
surc = collections.Counter(k.split('|')[0] for k in pd.read_sql('select szemely_id from szemely', con).szemely_id if k)
surc.update(k.split('|')[0] for k in own.index)
for n in [x for x in Gx.nodes if x.startswith('P:')]:
    k = n[2:]
    if k in own.index and len(own[k]) <= 8 and surc[k.split('|')[0]] <= 4:
        for h in own[k]:
            hn = 'H:' + h
            if not Gx.has_node(hn): Gx.add_node(hn, kind='haz', label=f"{Hi.kerulet[h]}. {Hi.utca[h]} {Hi.hazszam[h]}")
            Gx.add_edge(n, hn, rel='tulajdonosa(nevkulcs)')
for r in K[K.tipus == 'kozjegyzoi_ceg_ingatlan'].itertuples():
    f = 'F:' + firmkey(r.honnan); h = 'H:' + r.hova
    if Gx.has_node(f):
        if not Gx.has_node(h): Gx.add_node(h, kind='haz', label=f"{Hi.kerulet.get(r.hova,'')}. {Hi.utca.get(r.hova,'')} {Hi.hazszam.get(r.hova,'')}")
        Gx.add_edge(f, h, rel='ceg_tulajdona')
comps = sorted(nx.connected_components(Gx), key=len, reverse=True)
kinds = lambda c: collections.Counter(Gx.nodes[n]['kind'] for n in c)
ST['elithalo'] = dict(csucs=Gx.number_of_nodes(), el=Gx.number_of_edges(), tipus=dict(collections.Counter(nx.get_node_attributes(Gx, 'kind').values())),
                      komponens=len(comps), legnagyobb=[dict(kinds(c)) for c in comps[:8]],
                      haromfajta_komponens=sum(1 for c in comps if len(kinds(c)) == 3))
# személy–személy vetület: közös cég vagy közös ház
P = [n for n in Gx if n.startswith('P:')]
proj = nx.bipartite.weighted_projected_graph(Gx.subgraph([n for n in Gx if not n.startswith('P:')] + P), P) if False else None
PP = nx.Graph()
for n in Gx:
    if n.startswith('P:'): continue
    ps = [m for m in Gx[n] if m.startswith('P:')]
    for i in range(len(ps)):
        for j in range(i + 1, len(ps)):
            w = PP[ps[i]][ps[j]]['weight'] + 1 if PP.has_edge(ps[i], ps[j]) else 1; PP.add_edge(ps[i], ps[j], weight=w)
bc = nx.betweenness_centrality(Gx)
topb = sorted([(n, v) for n, v in bc.items() if v > 0], key=lambda x: -x[1])[:15]
ST['elithalo']['szemely_vetulet'] = dict(csucs=PP.number_of_nodes(), el=PP.number_of_edges(), komponens=nx.number_connected_components(PP) if PP.number_of_nodes() else 0)
ST['elithalo']['kozvetitok_top'] = [dict(csucs=Gx.nodes[n]['label'], fajta=Gx.nodes[n]['kind'], fokszam=Gx.degree(n), kozottiseg=round(v, 4)) for n, v in topb]
# ábra: a legnagyobb 6 vegyes komponens
sel = [c for c in comps if len(kinds(c)) >= 2][:6]
fig, axs = plt.subplots(2, 3, figsize=(11, 7.2))
COLK = {'szemely': '#4e79a7', 'ceg': '#f28e2b', 'haz': '#9c9c9c'}
for ax, c in zip(axs.flat, sel):
    sg = Gx.subgraph(c); pos = nx.spring_layout(sg, seed=3, k=0.9)
    nx.draw_networkx_edges(sg, pos, ax=ax, edge_color='#bbb', width=.8)
    for kd, shp in [('haz', 's'), ('ceg', 'D'), ('szemely', 'o')]:
        nl = [n for n in sg if sg.nodes[n]['kind'] == kd]
        nx.draw_networkx_nodes(sg, pos, nodelist=nl, ax=ax, node_color=COLK[kd], node_shape=shp, node_size=[40 + 25 * sg.degree(n) for n in nl], edgecolors='white', linewidths=.8)
    ax.set_title(f"{kinds(c)['szemely']} személy · {kinds(c)['ceg']} cég · {kinds(c)['haz']} ház", fontsize=8.5); ax.set_axis_off()
for ax in list(axs.flat)[len(sel):]: ax.set_axis_off()
fig.legend([Line2D([0], [0], marker=m, color='w', markerfacecolor=COLK[k], ms=9) for k, m in [('szemely', 'o'), ('ceg', 'D'), ('haz', 's')]], ['személy (cégjegyző)', 'cég', 'ház'], loc='lower center', ncol=3, frameon=False, fontsize=8)
fig.suptitle('Személy–cég–ház hálózatok: a legnagyobb összefüggő csoportok (névtelenítve)', x=0.01, ha='left', fontsize=11)
fig.text(0.01, 0.005, f'Közjegyzői cégjegyzések 1929 × ingatlan-címtár 1933 × telefonkönyv 1929. 051. {CRED}', fontsize=6.3, color='#777')
fig.tight_layout(rect=(0, 0.04, 1, 0.96)); fig.savefig(OUT + '051_abra3_elithalo.png', dpi=200); plt.close(fig)
nx.write_graphml(Gx, '/home/claude/work/ing/051_elithalo.graphml')
json.dump(ST, open('/home/claude/work/ing/051_halozat.json', 'w'), ensure_ascii=False, indent=1, default=lambda x: int(x) if isinstance(x, (np.integer,)) else float(x) if isinstance(x, np.floating) else str(x))
print(json.dumps({k: v for k, v in ST['tokearamlas'].items() if k not in ('od_db', 'villa_masodlakas_od')}, ensure_ascii=False, default=str))
print(json.dumps({k: v for k, v in ST['elithalo'].items()}, ensure_ascii=False, default=str)[:2500])
print(od.to_string())
