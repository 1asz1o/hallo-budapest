# 056 – földrajzi-e a cégháló? Távolsági próbák permutációs nullmodellel
import re, json, math, collections, sqlite3, unicodedata
import pandas as pd, numpy as np, networkx as nx
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
src = open('051_halozat.py', encoding='utf-8').read()
ns = {'re': re, 'fold': fold}
exec(src[src.index("FST = {"):src.index("for r in KR.itertuples()")].split('FIRMRE = ')[0], ns)  # firmkey
firmkey = ns['firmkey']
def pkey(n):
    n = re.sub(r'^(?:(?:özv|dr|ifj|id|néhai|kk|br|gr|v|vitéz)\.?\s+)+', '', (n or '').strip(), flags=re.I)
    n = re.split(r'\s+és\s+|,|\(|\s+dr\.?', n)[0]
    m = re.match(r"^([A-ZÁÉÍÓÖŐÚÜŰ][\w\-']{2,})\s+([A-ZÁÉÍÓÖŐÚÜŰ]\w{2,})", n)
    return fold(m.group(1)) + '|' + fold(m.group(2)) if m else None
con = sqlite3.connect('048_hallo_budapest_1929-1933.gpkg')
KR = pd.read_sql('select nev,ceg_nev,szervezet_id,tetel_id_kapcsolt,lat,lon,haz_id_kapcsolt from kozjegyzoi_resztvevo', con)
SZ = pd.read_sql('select szervezet_id,tetel_id from szervezet', con)
T = pd.read_sql('select tetel_id,lat,lon from tetel where lat is not null', con).set_index('tetel_id')
H = pd.DataFrame(json.load(open('ing1933_geo.json'))).set_index('haz_id')
s2t = dict(zip(SZ.szervezet_id, SZ.tetel_id))
def tcoord(tid):
    if not tid or tid not in T.index: return None
    r = T.loc[tid]; r = r.iloc[0] if isinstance(r, pd.DataFrame) else r
    return (float(r.lat), float(r.lon))
G = nx.read_graphml('051_elithalo.graphml')
# cégek helye: a közjegyzői sorok szervezet_id → telefonkönyvi tétel
floc = collections.defaultdict(list)
for r in KR.itertuples():
    fn = r.ceg_nev or ''
    if r.szervezet_id and fn:
        c = tcoord(s2t.get(r.szervezet_id))
        if c: floc['F:' + firmkey(fn)].append(c)
# cég mint résztvevő saját címmel; telefonkönyvi szervezet azonos névkulccsal
for r in KR.itertuples():
    if r.ceg_nev and r.nev == r.ceg_nev and r.lat == r.lat and r.lat: floc['F:' + firmkey(r.nev)].append((r.lat, r.lon))
SZn = pd.read_sql('select szervezet_id,nev,tetel_id from szervezet', con)
kidx = collections.defaultdict(list)
for r in SZn.itertuples(): kidx['F:' + firmkey(r.nev)].append(r.tetel_id)
for n in G:
    if n.startswith('F:') and n not in floc and len(kidx.get(n, [])) == 1:
        c = tcoord(kidx[n][0])
        if c: floc[n].append(c)
# szaknévsor és betűrendes névsor (1929): megkülönböztető szavak 6 betűs tövei mind szerepeljenek a tételben
GEN = set('magyar magyarorszagi budapesti budapest reszvenytarsasag reszvenytarsasaga tarsasag vallalat vallalata kozkereseti kepviselo kepviseloje mint elso altalanos orszagos hazai egyesult uj kiralyi kir reszveny ceg rt r t es az a'.split())
def toks(s):
    s = re.split(r'\s+mint\s+', fold(s))[-1] if ' mint a' in fold(s) else fold(s)
    return [w[:6] for w in re.findall(r'[a-z]+', s) if len(w) > 2 and w not in GEN]
TT = pd.read_sql("select nev,jelleg,lat,lon,forras_id from tetel where lat is not null and forras_id in ('TK1929SZ','TK1929B')", con)
ent = []; tidx = collections.defaultdict(set)
for i, r in enumerate(TT.itertuples()):
    ws = set(w[:6] for w in re.findall(r'[a-z]+', fold((r.nev or '') + ' ' + (r.jelleg or ''))) if len(w) > 2)
    ent.append((ws, (r.lat, r.lon), r.forras_id))
    for w in ws: tidx[w].add(i)
ST_SZ = collections.Counter()
for n in G:
    if not n.startswith('F:') or n in floc: continue
    lab = G.nodes[n].get('label', '')
    lab = re.split(r'\s+mint\s+(?:az?\s+)?', lab)[-1]
    ws = list(dict.fromkeys(toks(lab)))[:4]
    if len(ws) < 2 and not (len(ws) == 1 and len(ws[0]) >= 6): continue
    cand = set.intersection(*[tidx.get(w, set()) for w in ws]) if ws else set()
    if not cand or len(cand) > 15: ST_SZ['nincs_vagy_tul_sok'] += 1; continue
    pts = np.array([ent[i][1] for i in cand])
    if np.ptp(pts[:, 0]) < 0.012 and np.ptp(pts[:, 1]) < 0.018:
        floc[n].append(tuple(pts.mean(0))); ST_SZ['nevsor_' + ('szak' if any(ent[i][2] == 'TK1929SZ' for i in cand) else 'betu')] += 1
    else: ST_SZ['tobb_hely'] += 1
FL = {k: tuple(np.mean(v, axis=0)) for k, v in floc.items() if k in G}
# személyek lakóhelye: közjegyzői lakcím-geokód, különben kapcsolt telefontétel
ploc = collections.defaultdict(list)
for r in KR.itertuples():
    k = pkey(r.nev)
    if not k: continue
    if r.lat == r.lat and r.lat: ploc['P:' + k].append((r.lat, r.lon))
    else:
        c = tcoord(r.tetel_id_kapcsolt)
        if c: ploc['P:' + k].append(c)
PL = {k: v[0] for k, v in ploc.items() if k in G}
HL = {}
for n in G:
    if n.startswith('H:') and n[2:] in H.index:
        r = H.loc[n[2:]]
        if r.lat == r.lat and r.lat: HL[n] = (float(r.lat), float(r.lon))
def km(a, b): return math.hypot((a[0] - b[0]) * 111.32, (a[1] - b[1]) * 111.32 * math.cos(math.radians(47.5)))
rng = np.random.default_rng(56); ST = {}
def test(pairs, pool_a, pool_b, name, n=2000, null_b=None):
    """pairs: [(a,b)] ahol a,b kulcs; nullmodell: a b-oldali helyek véletlen újrakiosztása a pool_b-ből"""
    obs = np.array([km(pool_a[a], pool_b[b]) for a, b in pairs])
    B = list((null_b or pool_b).values()); sims_med = []; sims_1k = []
    for _ in range(n):
        idx = rng.integers(0, len(B), len(pairs))
        d = np.array([km(pool_a[a], B[j]) for (a, _), j in zip(pairs, idx)])
        sims_med.append(np.median(d)); sims_1k.append((d <= 1).mean())
    sims_med = np.array(sims_med); sims_1k = np.array(sims_1k)
    ST[name] = dict(n=len(pairs), median_km=round(float(np.median(obs)), 2), vart_median_km=round(float(sims_med.mean()), 2),
                    p_median=float((sims_med <= np.median(obs)).mean()), arany_1km=round(float((obs <= 1).mean()), 3), vart_arany_1km=round(float(sims_1k.mean()), 3),
                    z_1km=round(float(((obs <= 1).mean() - sims_1k.mean()) / (sims_1k.std() or 1)), 1))
    return obs, sims_med
# 1. cég–cég összefonódás (közös cégjegyző)
ff = set()
for p in G:
    if not p.startswith('P:'): continue
    fs = sorted(f for f in G[p] if f.startswith('F:') and f in FL)
    for i in range(len(fs)):
        for j in range(i + 1, len(fs)):
            if FL[fs[i]] != FL[fs[j]]: ff.add((fs[i], fs[j]))
ff = sorted(ff); o1, s1 = test(ff, FL, FL, 'ceg_ceg_osszefonodas')
# 2. cégjegyző lakóhelye – cég székhelye
pf = [(p, f) for p in G if p.startswith('P:') and p in PL for f in G[p] if f in FL]
o2, s2 = test(pf, PL, FL, 'cegjegyzo_lakohely_ceg')
# 3. cég székhelye – cég háza
fh = [(f, h) for f in G if f.startswith('F:') and f in FL for h in G[f] if h in HL]
Hi = H[(H.tetel_tipus == 'ingatlan') & H.lat.notna()]
cegH = {k: (float(r.lat), float(r.lon)) for k, r in Hi[Hi.tulajdonos_tipus == 'ceg'].iterrows()}
maganH = {k: (float(r.lat), float(r.lon)) for k, r in Hi[Hi.tulajdonos_tipus.isin(['maganszemely', 'hazaspar', 'tulajdonostarsak'])].sample(5000, random_state=1).iterrows()}
allH = cegH
o3, s3 = test(fh, FL, HL, 'ceg_szekhely_haz', null_b=allH)
# 4. cégjegyző lakóhelye – saját háza
ph = [(p, h) for p in G if p.startswith('P:') and p in PL for h in G[p] if h in HL and G[p][h].get('rel') == 'tulajdonosa(nevkulcs)']  # csak a cím nélküli (ritka név) kötések – a címalapú kötés körkörös lenne
o4, s4 = test(ph, PL, HL, 'cegjegyzo_lakohely_haz', null_b=maganH)
ST['lokalizalt'] = dict(ceg=len(FL), szemely=len(PL), haz=len(HL), ceg_osszes=sum(1 for n in G if n.startswith('F:')), szaknevsor=dict(ST_SZ))
json.dump(ST, open('056_stat.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(ST, ensure_ascii=False, indent=1))
# ábra: megfigyelt távolság-eloszlás vs. véletlen
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9})
fig, axs = plt.subplots(1, 4, figsize=(14, 3.6), sharey=False)
TT = [('ceg_ceg_osszefonodas', 'cég – cég\n(közös cégjegyző)', o1, FL, FL, ff), ('cegjegyzo_lakohely_ceg', 'cégjegyző lakóhelye – cég', o2, PL, FL, pf),
      ('ceg_szekhely_haz', 'cég székhelye – cég háza', o3, FL, allH, fh), ('cegjegyzo_lakohely_haz', 'cégjegyző lakóhelye – saját háza', o4, PL, maganH, ph)]
bins = np.arange(0, 12.5, 0.5)
for ax, (k, t, o, pa, pb, pairs) in zip(axs, TT):
    B = list(pb.values()); idx = rng.integers(0, len(B), len(pairs) * 20)
    rnd = np.array([km(pa[a], B[j]) for (a, _), j in zip(list(pairs) * 20, idx)])
    ax.hist(rnd, bins=bins, density=True, color='#cfcfcf', label='véletlen párosítás')
    ax.hist(o, bins=bins, density=True, histtype='step', lw=2, color='#d95f02', label='megfigyelt')
    s = ST[k]; ax.set_title(f"{t}\nn={s['n']} · medián {s['median_km']} km (véletlen {s['vart_median_km']})", fontsize=8.5, loc='left')
    ax.set_xlabel('távolság (km)'); ax.set_yticks([])
    for sp in ['top', 'right', 'left']: ax.spines[sp].set_visible(False)
axs[0].legend(fontsize=7.5, frameon=False)
fig.suptitle('Földrajzi-e a cégháló? Megfigyelt távolságok és véletlen párosítás (permutáció, 2000×)', x=0.01, ha='left', fontsize=11)
fig.text(0.01, 0.005, 'Közjegyzői okiratok 1925–1935 × telefonkönyv 1929 × ingatlan-címtár 1933. 056. © 2026 Ferenczi László, CC BY 4.0', fontsize=6.3, color='#777')
fig.tight_layout(rect=(0, 0.04, 1, 0.92)); fig.savefig('abrak/056_abra1_foldrajzi_proba.png', dpi=200); plt.close(fig)

# ---- export: georeferált cégháló a honlapra ----
FIRMOK = re.compile(r'\b(Rt|rt|Bank|Társaság|Takarékpénztár|Vállalat|Egyesület|Szövetkezet|Szövetkezete|gyár|Gyár|Kft|Részvénytársaság|Intézet|Vasút|Csarnok|Fürdő|Művek|művek|Társa|Utóda|Testvérek)\b|gyár')
def nice(n):
    l = re.split(r'\s+mint\s+(?:az?\s+)?', G.nodes[n].get('label', ''))[-1]
    l = re.sub(r'\s+(budapesti|képviselője|Képviselője).*$', '', l).strip(' ,.')
    return l if FIRMOK.search(l) and not re.search(r'\bdr\b|báró', l) else 'egyéni cég'
NAMED = json.load(open('058_megnevezett.json'))
feats = []; fid = {}
for n, (la, lo) in FL.items():
    fid[n] = len(fid)
    jz = sum(1 for x in G[n] if x.startswith('P:')); hz = sum(1 for x in G[n] if x.startswith('H:'))
    feats.append(dict(type='Feature', id=fid[n], geometry=dict(type='Point', coordinates=[round(lo, 5), round(la, 5)]), properties=dict(id=fid[n], k='c', nev=nice(n), jz=jz, hz=hz, szem=' · '.join(sorted(NAMED[p] for p in G[n] if p in NAMED)))))
lines = []; seen = set(); deg = collections.Counter()
for p in G:
    if not p.startswith('P:'): continue
    fs = sorted(f for f in G[p] if f in FL)
    for i in range(len(fs)):
        for j in range(i + 1, len(fs)):
            a, b = fs[i], fs[j]; key = (a, b)
            if key in seen:
                for L in lines:
                    if L['properties'].get('_k') == key: L['properties']['w'] += 1
                continue
            seen.add(key); deg[a] += 1; deg[b] += 1
            lines.append(dict(type='Feature', geometry=dict(type='LineString', coordinates=[[round(FL[a][1], 5), round(FL[a][0], 5)], [round(FL[b][1], 5), round(FL[b][0], 5)]]), properties=dict(t='ff', a=fid[a], b=fid[b], w=1, _k=key)))
hfe = []; hid = {}
for f in FL:
    for h in G[f]:
        if h in HL and h[2:] in H.index and H.loc[h[2:]].tulajdonos_tipus == 'ceg':
            if h not in hid:
                hid[h] = len(hid); r = H.loc[h[2:]]
                hfe.append(dict(type='Feature', geometry=dict(type='Point', coordinates=[round(HL[h][1], 5), round(HL[h][0], 5)]), properties=dict(k='h', ker=r.kerulet, a=fid[f])))
            lines.append(dict(type='Feature', geometry=dict(type='LineString', coordinates=[[round(FL[f][1], 5), round(FL[f][0], 5)], [round(HL[h][1], 5), round(HL[h][0], 5)]]), properties=dict(t='fh', a=fid[f], b=-1, w=1)))
for L in lines: L['properties'].pop('_k', None)
for f in feats: f['properties']['ff'] = deg.get([k for k, v in fid.items() if v == f['id']][0], 0)
json.dump(dict(cegek=dict(type='FeatureCollection', features=feats), hazak=dict(type='FeatureCollection', features=hfe), elek=dict(type='FeatureCollection', features=lines)),
          open('/home/claude/work/site/data/cegek_geo.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('geo-export', len(feats), len(hfe), sum(1 for l in lines if l['properties']['t'] == 'ff'), sum(1 for l in lines if l['properties']['t'] == 'fh'))

# ---- 058b: élek rétegzése távolság szerint (helyi / kerületi / városi) + véletlen várható arányok ----
def cls(d): return 'helyi' if d <= 1 else ('keruleti' if d <= 3 else 'varosi')
Dj = json.load(open('/home/claude/work/site/data/cegek_geo.json'))
for L in Dj['elek']['features']:
    (x1, y1), (x2, y2) = L['geometry']['coordinates']
    d = km((y1, x1), (y2, x2)); L['properties']['km'] = round(d, 2); L['properties']['r'] = cls(d)
obs = collections.defaultdict(collections.Counter)
for L in Dj['elek']['features']: obs[L['properties']['t']][L['properties']['r']] += 1
def nullshare(pairs, pa, pool, n=200):
    B = list(pool.values()); c = collections.Counter()
    for _ in range(n):
        idx = rng.integers(0, len(B), len(pairs))
        for (a, _), j in zip(pairs, idx): c[cls(km(pa[a], B[j]))] += 1
    tot = sum(c.values()); return {k: round(v / tot, 3) for k, v in c.items()}
fh_c = [(f, h) for f in G if f.startswith('F:') and f in FL for h in G[f] if h in HL and h[2:] in H.index and H.loc[h[2:]].tulajdonos_tipus == 'ceg']
ff_c = []
for L in Dj['elek']['features']:
    if L['properties']['t'] == 'ff':
        a = [k for k, v in fid.items() if v == L['properties']['a']][0]; b = [k for k, v in fid.items() if v == L['properties']['b']][0]; ff_c.append((a, b))
Dj['retegek'] = {t: dict(megfigyelt={k: obs[t].get(k, 0) for k in ['helyi', 'keruleti', 'varosi']}, vart_arany=nullshare(ff_c if t == 'ff' else fh_c, FL, FL if t == 'ff' else cegH)) for t in ['ff', 'fh']}
json.dump(Dj, open('/home/claude/work/site/data/cegek_geo.json', 'w'), ensure_ascii=False, separators=(',', ':'))
ST['retegek'] = Dj['retegek']; json.dump(ST, open('056_stat.json', 'w'), ensure_ascii=False, indent=1)
print('retegek', json.dumps(Dj['retegek'], ensure_ascii=False))
