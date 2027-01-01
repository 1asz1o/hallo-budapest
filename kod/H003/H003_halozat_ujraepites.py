# H003 – a Hálózatkutatás fül (Céghálók 1925–1935) újraépítése a teljes közjegyzői okiratsorból (164)
#        a javított cégazonosítókkal (H001), a régi 1 076 okiratos minta (051/056, 165) helyett.
# Bemenet: 10_halozat/164_kj_kapcsolatok.csv, 10_halozat/H001_kj_cegnev_megfeleltetes.csv, H001_kj_cegek_egyseges.csv,
#          12_ingatlan_cimtar/048_haztulajdonosok_1933.csv, 11_adatbazis/048_hallo_budapest_1929-1933.gpkg (telefonkönyv 1929),
#          19_cegmutato_1921/168_cegmutato_1921_geo.csv
# Kimenet: data/cegek_halo.json (ff, pfh), data/cegek_geo.json (cegek, hazak, elek, retegek), H003_stat.json, H003_abra*.png
import csv, re, json, math, sqlite3, collections, itertools, unicodedata, sys
import numpy as np, networkx as nx
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

I = sys.argv[1] if len(sys.argv) > 1 else 'in/'          # bemeneti mappa
O = sys.argv[2] if len(sys.argv) > 2 else 'out/'         # kimeneti mappa
EV0, EV1 = 1925, 1935
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
ST = {}

# ---------- H001-es kulcsfüggvény (cégnév → egységes azonosító) ----------
_src = open(I + 'H001_kj_cegnev_konkordancia_javitas.py', encoding='utf-8').read().split('# ---- bemenet')[0]
_ns = {}; sys_argv = sys.argv; sys.argv = ['x']; exec(_src, _ns); sys.argv = sys_argv
kulcs = _ns['kulcs']
MAP = {r['ceg_kulcs']: r['egyseges_id'] for r in csv.DictReader(open(I + 'H001_kj_cegnev_megfeleltetes.csv', encoding='utf-8'))}
CEG = {r['egyseges_id']: r for r in csv.DictReader(open(I + 'H001_kj_cegek_egyseges.csv', encoding='utf-8'))}
KMAP = {}                                                 # tömör kulcs → azonosító (a névalakokból)
for r in csv.DictReader(open(I + 'H001_kj_cegnev_megfeleltetes.csv', encoding='utf-8')):
    KMAP.setdefault(kulcs(r['nyers_leggyakoribb']), r['egyseges_id'])
for e, r in CEG.items():
    for a in r['nevalakok'].split(' | '): KMAP.setdefault(kulcs(re.sub(r' \(\d+\)$', '', a)), e)
def ceg_id(nev):
    k = kulcs(nev)
    return KMAP.get(k) if len(k) >= 6 else None

# ---------- utca-aláírás (kerület + utcanév első szava) és házszám ----------
ROM = r'(?:XIV|XIII|XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I)'
UT = re.compile(r'([A-ZÁÉÍÓÖŐÚÜŰ][\wáéíóöőúüű\'-]+)[\s-]*(?:u\.|utca|út|útja|tér|tere|krt\.?|körút|rakpart|sor|fasor|köz|sétány|lejtő|dűlő)', re.I)
def cim_al(s):
    s = s or ''
    m = re.search(r'\b' + ROM + r'\.', s); ker = m.group(0)[:-1] if m else ''
    u = UT.search(s); ut = fold(u.group(1)) if u else ''
    h = re.search(r'(?:u\.|utca|út|tér|krt\.?|körút|rakpart|sor|fasor|köz)\s*(\d+)', s); hsz = h.group(1) if h else ''
    return ker, ut, hsz
def pk(nev):
    """személynév-kulcs a 164-es szemely_kulcs mintájára: kisbetűs vezeték- és utónév, címek nélkül"""
    n = re.sub(r'^(?:(?:özv|dr|ifj|id|néhai|br|gr|báró|gróf|vitéz|v)\.?\s+)+', '', (nev or '').strip(), flags=re.I)
    n = re.split(r'\s+(?:és|s)\s+|,|\(|\s+dr\.?\s', n)[0]
    w = re.findall(r"[A-ZÁÉÍÓÖŐÚÜŰ][\wáéíóöőúüű'-]+", n)
    return (w[0] + ' ' + w[1]).lower() if len(w) >= 2 else None

# ---------- 1) közjegyzői résztvevők az ablakban; személyazonosság név + lakcím ----------
K = [r for r in csv.DictReader(open(I + '164_kj_kapcsolatok.csv', encoding='utf-8')) if EV0 <= int(r['ev']) <= EV1]
for r in K: r['_al'] = cim_al(r['lakhely']); r['_sig'] = '|'.join(r['_al'][:2]) if r['_al'][1] else ''
sigs = collections.defaultdict(set)
for r in K:
    if r['szemely_kulcs'] and r['_sig']: sigs[r['szemely_kulcs']].add(r['_sig'])
def szem_id(r):
    k = r['szemely_kulcs']
    if not k: return None
    S = sigs.get(k, set())
    if len(S) <= 1: return 'P:' + k + ('|' + next(iter(S)) if S else '')
    return 'P:' + k + '|' + r['_sig'] if r['_sig'] else None      # azonos név több címmel: cím nélkül nem köthető
pf = collections.defaultdict(set); plak = {}; fj = collections.defaultdict(set); fok = collections.defaultdict(set)
for r in K:
    p = szem_id(r)
    if not p: continue
    plak.setdefault(p, r['_al'])
    if r['ceg_kulcs'] and r['ceg_kulcs'] in MAP:
        f = MAP[r['ceg_kulcs']]; pf[p].add(f); fj[f].add(p); fok[f].add(r['id'])
ST['ablak'] = f'{EV0}–{EV1}'
ST['okirat'] = len({r['id'] for r in K}); ST['resztvevo_sor'] = len(K); ST['ceg'] = len(fj); ST['szemely_cegnel'] = len(pf)
ST['szemely_kettos_nev_szetvalasztva'] = sum(1 for k, s in sigs.items() if len(s) > 1)

# ---------- 2) házak 1933; cégtulajdon és magántulajdon kötése ----------
HZ = {}
for r in csv.DictReader(open(I + '048_haztulajdonosok_1933.csv', encoding='utf-8-sig'), delimiter=';'):
    if r['tetel_tipus'] != 'ingatlan' or not r['lat']: continue
    HZ[r['haz_id']] = dict(ker=r['kerulet'], ut=fold((UT.search(r['utca'] + ' utca') or re.match('(.*)', r['utca'])).group(1)), hsz=(re.match(r'\d+', r['hazszam'] or '') or [''])[0],
                           lat=float(r['lat']), lon=float(r['lon']), tip=r['tulajdonos_tipus'], nev=r['tulajdonos_nev'], lak=r['tulajdonos_lakcim'])
fh = collections.defaultdict(set); ceg_haz_ossz = 0
for h, x in HZ.items():
    if x['tip'] != 'ceg': continue
    ceg_haz_ossz += 1
    nev = re.sub(r'\s+(?:és|s)\s+tsai\.?$', '', x['nev'] or '').strip()
    e = ceg_id(nev)
    if e and e in fj: fh[e].add(h)
# magánszemély-tulajdonos = cégjegyző: név + azonos utca (a lakcíme vagy maga a ház), a kulcs a kötetben egyszer szerepel
own = collections.defaultdict(list)
for h, x in HZ.items():
    if x['tip'] in ('ceg', 'kozuleti', 'egyhazi'): continue
    k = pk(x['nev'])
    if k: own[k].append(h)
ph = collections.defaultdict(set)
for p in pf:
    k = p[2:].split('|')[0]; ker, ut, hsz = plak[p]
    if not ut or k not in own or len(own[k]) > 3: continue
    for h in own[k]:
        x = HZ[h]; lk, lu, lh = cim_al(x['lak'])
        if (x['ut'] and x['ut'][:6] == ut[:6] and (not ker or x['ker'] == ker)) or (lu and lu[:6] == ut[:6]) or (x['lak'] or '').lower().startswith(('u. o', 'u.o', 'ugyanott')) and x['ut'][:6] == ut[:6]:
            ph[p].add(h)
ST['ceg_haz_1933'] = ceg_haz_ossz; ST['ceg_haz_kotve'] = sum(len(v) for v in fh.values()); ST['hazbirtokos_ceg'] = len(fh)
ST['cegjegyzo_haztulajdonos'] = len(ph); ST['cegjegyzo_haz'] = sum(len(v) for v in ph.values())

# ---------- 3) telefonkönyv 1929: cégek székhelye, személyek azonosítása ----------
con = sqlite3.connect(I + '048_hallo_budapest_1929-1933.gpkg')
T = {r[0]: r[1:] for r in con.execute("select tetel_id,lat,lon,nev,kerulet,utca,hazszam,forras_id,jelleg from tetel")}
FL = {}; FLm = collections.Counter()
for sid, nev, tid in con.execute('select szervezet_id,nev,tetel_id from szervezet'):
    e = ceg_id(nev)
    if e and e in fj and tid in T and T[tid][0] and e not in FL: FL[e] = (T[tid][0], T[tid][1]); FLm['telefonkonyv_szervezet'] += 1
GEN = set('magyar magyarorszagi budapesti budapest reszvenytarsasag tarsasag vallalat vallalata kozkereseti elso altalanos orszagos hazai egyesult kiralyi reszveny ceg es az'.split())
tidx = collections.defaultdict(set); ent = []
for tid, (la, lo, nev, ker, ut, hsz, fr, jel) in T.items():
    if not la or fr not in ('TK1929SZ', 'TK1929B'): continue
    ws = {w[:6] for w in re.findall(r'[a-z]+', fold((nev or '') + ' ' + (jel or ''))) if len(w) > 2}
    for w in ws: tidx[w].add(len(ent))
    ent.append(((la, lo), fr))
for e in fj:
    if e in FL: continue
    ws = list(dict.fromkeys(w[:6] for w in re.findall(r'[a-z]+', fold(CEG[e]['egyseges_nev'])) if len(w) > 2 and w not in GEN))[:4]
    if len(ws) < 2: continue
    cand = set.intersection(*[tidx.get(w, set()) for w in ws])
    if not cand or len(cand) > 15: continue
    pts = np.array([ent[i][0] for i in cand])
    if np.ptp(pts[:, 0]) < 0.012 and np.ptp(pts[:, 1]) < 0.018: FL[e] = tuple(pts.mean(0)); FLm['telefonkonyv_nevsor'] += 1
CM = {r['cm_id']: r for r in csv.DictReader(open(I + '168_cegmutato_1921_geo.csv', encoding='utf-8'))}
for e in fj:
    c = CM.get(CEG[e]['cm1921_id'])
    if e not in FL and c and c['lat'] and c['pontossag'] in ('hazszam', 'utca'): FL[e] = (float(c['lat']), float(c['lon'])); FLm['cegmutato_1921'] += 1
ST['ceg_lokalizalt'] = len(FL); ST['ceg_lokalizalas_modja'] = dict(FLm)
# személyek: telefonkönyvi előfizető azonos névvel és azonos címmel (utca + házszám) → név megjeleníthető; egyébként csak a cím geokódja
TP = collections.defaultdict(list)
for tid, (la, lo, nev, ker, ut, hsz, fr, jel) in T.items():
    if fr != 'TK1929B' or not la: continue
    k = pk(nev)
    if k: TP[k].append((fold((UT.search((ut or '') + ' utca') or re.match('(.*)', ut or '')).group(1)), (re.match(r'\d+', hsz or '') or [''])[0], la, lo, nev))
NAMED, PL = {}, {}
for p in pf:
    k = p[2:].split('|')[0]; ker, ut, hsz = plak[p]
    if not ut: continue
    for tu, th, la, lo, nev in TP.get(k, []):
        if tu[:6] == ut[:6] and hsz and th == hsz:
            NAMED[p] = re.sub(r'\s+', ' ', nev).strip(' ,.'); PL[p] = (la, lo); break
# lakóhely-geokód a többieknek: 1933-as ház azonos utcával és házszámmal
HI = {}
for h, x in HZ.items(): HI.setdefault((x['ker'], x['ut'][:6], x['hsz']), (x['lat'], x['lon']))
for p in pf:
    if p in PL: continue
    ker, ut, hsz = plak[p]
    if ut and hsz and (ker, ut[:6], hsz) in HI: PL[p] = HI[(ker, ut[:6], hsz)]
ST['szemely_megnevezett'] = len(NAMED); ST['szemely_lokalizalt'] = len(PL)

# ---------- 4) címkék ----------
FIRMOK = re.compile(r'\b(Rt|rt|Bank|bank|Társaság|Takarékpénztár|Vállalat|Egyesület|Szövetkezet|Szövetkezete|Kft|Részvénytársaság|Intézet|Vasút|Csarnok|Fürdő|Művek|Társa|Társai|Utóda|Testvérek|Fiai|Hitelszövetkezet|Központ|Iroda|Rt\.)\b|gyár|Gyár|üzem|Üzem')
def cnev(e):
    l = CEG[e]['egyseges_nev']
    return l if FIRMOK.search(l) and not re.search(r'\bdr\.?\s|báró|gróf', l, re.I) else 'egyéni cég'
def hnev(h): return f"ház, {HZ[h]['ker']}. ker."

# ---------- 5) cégek összefonódása (ff) ----------
FF = nx.Graph()
for p, fs in pf.items():
    for a, b in itertools.combinations(sorted(fs), 2):
        w = FF.get_edge_data(a, b, {'w': 0})['w']; FF.add_edge(a, b, w=w + 1)
comps = sorted(nx.connected_components(FF), key=len, reverse=True)
ffn = [n for c in comps for n in sorted(c)]; fi = {n: i for i, n in enumerate(ffn)}; gi = {n: g for g, c in enumerate(comps) for n in c}
ff = dict(nodes=[dict(l=cnev(n), g=gi[n], h=len(fh.get(n, ())), j=len(fj[n]), d=FF.degree(n)) for n in ffn],
          edges=[[fi[a], fi[b], d['w']] for a, b, d in FF.edges(data=True)])
ST['ff'] = dict(ceg=FF.number_of_nodes(), el=FF.number_of_edges(), komponens=len(comps), legnagyobb=len(comps[0]) if comps else 0,
                kozos_cegjegyzo=sum(1 for p, fs in pf.items() if len(fs) >= 2))

# ---------- 6) személy–cég–ház (pfh): a több kapcsolatú személyek, a cégek és házaik ----------
PG = nx.Graph()
for p, fs in pf.items():
    if len(fs) + len(ph.get(p, ())) < 2: continue                 # csak az összekötő személyek
    for f in fs: PG.add_edge(p, f)
    for h in ph.get(p, ()): PG.add_edge(p, h)
for f in list(PG):
    if f.startswith('KJC'):
        for h in fh.get(f, ()): PG.add_edge(f, h)
kind = lambda n: 'p' if n.startswith('P:') else ('c' if n.startswith('KJC') else 'h')
pcomps = [c for c in sorted(nx.connected_components(PG), key=len, reverse=True) if len({kind(n) for n in c}) >= 2 and len(c) >= 5]
ST['pfh_komponens'] = len(pcomps); ST['pfh_legnagyobb'] = len(pcomps[0]) if pcomps else 0
# a legnagyobb komponens túl nagy a böngészőben: a 40 csoportból az óriáskomponens helyett annak 2-magját mutatjuk, ha 400 csomópontnál nagyobb
sel = pcomps[:40]
if sel and len(sel[0]) > 400:
    core = nx.k_core(PG.subgraph(sel[0]).copy(), 2)
    big = max(nx.connected_components(core), key=len) if core.number_of_nodes() else set()
    ST['pfh_oriaskomponens_2mag'] = len(big); sel = [big] + sel[1:]
pn = [n for c in sel for n in sorted(c)]; pi = {n: i for i, n in enumerate(pn)}; pg = {n: g for g, c in enumerate(sel) for n in c}
def plab(n):
    k = kind(n)
    return cnev(n) if k == 'c' else (hnev(n) if k == 'h' else NAMED.get(n, 'személy'))
pnodes = []
for n in pn:
    d = dict(t=kind(n), l=plab(n), g=pg[n], d=sum(1 for x in PG[n] if x in pi))
    if n in NAMED: d['nev'] = 1
    pnodes.append(d)
pfh = dict(nodes=pnodes, edges=[[pi[a], pi[b]] for a, b in PG.edges() if a in pi and b in pi])
ST['pfh'] = dict(csoport=len(sel), csomopont=len(pn), el=len(pfh['edges']), szemely=sum(1 for n in pn if kind(n) == 'p'),
                 ceg=sum(1 for n in pn if kind(n) == 'c'), haz=sum(1 for n in pn if kind(n) == 'h'), megnevezett=sum(1 for n in pn if n in NAMED))
json.dump(dict(pfh=pfh, ff=ff), open(O + 'cegek_halo.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------- 7) georeferált háló, távolsági próbák ----------
def km(a, b): return math.hypot((a[0] - b[0]) * 111.32, (a[1] - b[1]) * 111.32 * math.cos(math.radians(47.5)))
rng = np.random.default_rng(56)
HL = {h: (x['lat'], x['lon']) for h, x in HZ.items()}
cegH = {h: HL[h] for h, x in HZ.items() if x['tip'] == 'ceg'}
mag = [h for h, x in HZ.items() if x['tip'] not in ('ceg', 'kozuleti', 'egyhazi')]
maganH = {h: HL[h] for h in rng.choice(mag, 5000, replace=False)}
def test(pairs, pa, pb, name, null, n=2000):
    if not pairs: ST['proba_' + name] = dict(n=0); return np.array([])
    obs = np.array([km(pa[a], pb[b]) for a, b in pairs]); B = list(null.values()); med, k1 = [], []
    for _ in range(n):
        idx = rng.integers(0, len(B), len(pairs)); d = np.array([km(pa[a], B[j]) for (a, _), j in zip(pairs, idx)])
        med.append(np.median(d)); k1.append((d <= 1).mean())
    med, k1 = np.array(med), np.array(k1)
    ST['proba_' + name] = dict(n=len(pairs), median_km=round(float(np.median(obs)), 2), vart_median_km=round(float(med.mean()), 2),
                               p_median=round(float((med <= np.median(obs)).mean()), 4), arany_1km=round(float((obs <= 1).mean()), 3), vart_arany_1km=round(float(k1.mean()), 3))
    return obs
P_ff = sorted({(a, b) for a, b in FF.edges() if a in FL and b in FL and FL[a] != FL[b]})
P_pf = [(p, f) for p, fs in pf.items() if p in PL for f in fs if f in FL]
P_fh = [(f, h) for f, hs in fh.items() if f in FL for h in hs]
# 4. próba: csak a cím nélküli, ritka névre épülő kötések (a címalapú kötés körkörös lenne); ezek a hálóba nem kerülnek be
pkc = collections.Counter(p[2:].split('|')[0] for p in pf)
P_ph = [(p, own[p[2:].split('|')[0]][0]) for p in pf if p in PL and pkc[p[2:].split('|')[0]] == 1 and len(own.get(p[2:].split('|')[0], [])) == 1 and not ph.get(p)]
o1 = test(P_ff, FL, FL, 'ceg_ceg', FL); o2 = test(P_pf, PL, FL, 'cegjegyzo_ceg', FL)
o3 = test(P_fh, FL, HL, 'ceg_haz', cegH); o4 = test(P_ph, PL, HL, 'cegjegyzo_sajat_haz', maganH)
# ábra
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9})
fig, axs = plt.subplots(1, 4, figsize=(14, 3.6))
for ax, (k, t, o, pa, null, pairs) in zip(axs, [('ceg_ceg', 'cég – cég\n(közös cégjegyző)', o1, FL, FL, P_ff), ('cegjegyzo_ceg', 'cégjegyző lakóhelye – cég', o2, PL, FL, P_pf),
                                                 ('ceg_haz', 'cég székhelye – cég háza', o3, FL, cegH, P_fh), ('cegjegyzo_sajat_haz', 'cégjegyző lakóhelye – saját háza', o4, PL, maganH, P_ph)]):
    s = ST['proba_' + k]
    if not s['n']: ax.set_axis_off(); continue
    B = list(null.values()); idx = rng.integers(0, len(B), len(pairs) * 20)
    rnd = np.array([km(pa[a], B[j]) for (a, _), j in zip(list(pairs) * 20, idx)]); bins = np.arange(0, 12.5, 0.5)
    ax.hist(rnd, bins=bins, density=True, color='#cfcfcf', label='véletlen párosítás')
    ax.hist(o, bins=bins, density=True, histtype='step', lw=2, color='#d95f02', label='megfigyelt')
    ax.set_title(f"{t}\nn={s['n']} · medián {s['median_km']} km (véletlen {s['vart_median_km']})", fontsize=8.5, loc='left')
    ax.set_xlabel('távolság (km)'); ax.set_yticks([])
    for sp in ['top', 'right', 'left']: ax.spines[sp].set_visible(False)
axs[0].legend(fontsize=7.5, frameon=False)
fig.suptitle('Földrajzi-e a cégháló? Megfigyelt távolságok és véletlen párosítás (permutáció, 2000×)', x=0.01, ha='left', fontsize=11)
fig.text(0.01, 0.005, f'Közjegyzői okiratok {EV0}–{EV1} ({ST["okirat"]:,} okirat) × telefonkönyv 1929 × ingatlan-címtár 1933. '.replace(',', ' ') + '© 2026 Ferenczi László, CC BY 4.0', fontsize=6.3, color='#777')
fig.tight_layout(rect=(0, 0.04, 1, 0.92)); fig.savefig(O + 'H003_abra1_foldrajzi_proba.png', dpi=200); plt.close(fig)
# export
fid = {e: i for i, e in enumerate(sorted(FL))}
feats = [dict(type='Feature', id=fid[e], geometry=dict(type='Point', coordinates=[round(FL[e][1], 5), round(FL[e][0], 5)]),
              properties=dict(id=fid[e], k='c', nev=cnev(e), jz=len(fj[e]), hz=len(fh.get(e, ())), szem=' · '.join(sorted(NAMED[p] for p in fj[e] if p in NAMED)),
                              ff=sum(1 for x in FF[e] if x in FL) if e in FF else 0)) for e in sorted(FL)]
def cls(d): return 'helyi' if d <= 1 else ('keruleti' if d <= 3 else 'varosi')
lines = []
for a, b in P_ff:
    d = km(FL[a], FL[b]); lines.append(dict(type='Feature', geometry=dict(type='LineString', coordinates=[[round(FL[a][1], 5), round(FL[a][0], 5)], [round(FL[b][1], 5), round(FL[b][0], 5)]]),
                                           properties=dict(t='ff', a=fid[a], b=fid[b], w=FF[a][b]['w'], km=round(d, 2), r=cls(d))))
hfe, hseen = [], set()
for f, h in P_fh:
    if h not in hseen:
        hseen.add(h); hfe.append(dict(type='Feature', geometry=dict(type='Point', coordinates=[round(HL[h][1], 5), round(HL[h][0], 5)]), properties=dict(k='h', ker=HZ[h]['ker'], a=fid[f])))
    d = km(FL[f], HL[h]); lines.append(dict(type='Feature', geometry=dict(type='LineString', coordinates=[[round(FL[f][1], 5), round(FL[f][0], 5)], [round(HL[h][1], 5), round(HL[h][0], 5)]]),
                                           properties=dict(t='fh', a=fid[f], b=-1, w=1, km=round(d, 2), r=cls(d))))
def nullshare(pairs, pa, pool, n=200):
    B = list(pool.values()); c = collections.Counter()
    for _ in range(n):
        idx = rng.integers(0, len(B), len(pairs))
        for (a, _), j in zip(pairs, idx): c[cls(km(pa[a], B[j]))] += 1
    t = sum(c.values()) or 1; return {k: round(c[k] / t, 3) for k in ['helyi', 'keruleti', 'varosi']}
obs = collections.defaultdict(collections.Counter)
for L in lines: obs[L['properties']['t']][L['properties']['r']] += 1
ret = {t: dict(megfigyelt={k: obs[t].get(k, 0) for k in ['helyi', 'keruleti', 'varosi']}, vart_arany=nullshare(P_ff if t == 'ff' else P_fh, FL, FL if t == 'ff' else cegH)) for t in ['ff', 'fh']}
json.dump(dict(cegek=dict(type='FeatureCollection', features=feats), hazak=dict(type='FeatureCollection', features=hfe),
               elek=dict(type='FeatureCollection', features=lines), retegek=ret), open(O + 'cegek_geo.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
ST['geo'] = dict(ceg=len(feats), haz=len(hfe), ff_el=len(P_ff), fh_el=len(P_fh)); ST['retegek'] = ret

# ---------- 8) jellemző csoportok (a szöveghez): legnagyobb ff-komponens legtöbb kapcsolatú cégei, legtöbb házú cégek ----------
ST['top_ff_fok'] = [(CEG[n]['egyseges_nev'], FF.degree(n)) for n in sorted(FF, key=lambda n: -FF.degree(n))[:15]]
ST['top_haz'] = [(CEG[e]['egyseges_nev'], len(v)) for e, v in sorted(fh.items(), key=lambda z: -len(z[1]))[:15]]
ST['top_jegyzo'] = [(CEG[e]['egyseges_nev'], len(v)) for e, v in sorted(fj.items(), key=lambda z: -len(z[1]))[:15]]
ST['komponensek'] = [[CEG[n]['egyseges_nev'] for n in sorted(c, key=lambda n: -FF.degree(n))[:6]] + [len(c)] for c in comps[1:9]]
json.dump(ST, open(O + 'H003_stat.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in ST.items() if not k.startswith('top') and k != 'komponensek'}, ensure_ascii=False))
