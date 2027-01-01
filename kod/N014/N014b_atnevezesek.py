# N014b – utcaátnevezések adatvezérelt felderítése és a lokalizálatlan címek pótlása (szigorított változat, visszatartásos ellenőrzéssel)
# Bizonyíték: ugyanaz az előfizető (hívószám, vagy ritka névkulcs) UGYANAZZAL a házszámmal egy közeli (≤ 13 év) kötetben már lokalizált címen szerepel
# → szavazat „(kerület, korabeli utcakulcs) → mai utca”. Elfogadás: ≥ 3 különböző előfizető, ≥ 70% egyetértés, a régi utca házszámainak ≥ 50%-a
# létezik a mai utcán (legalább 3 házszám), és a mai utca a korabeli kerülettel összeférő mai kerületben van. Láncolt (iteratív) feloldás.
import pandas as pd, numpy as np, json, re, collections, unicodedata, random
A = pd.read_pickle('/home/claude/N014/out_alap.pkl')
A = A[A.szakasz == 'budapest'].copy().reset_index(drop=True)
OSM = '/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/osm/budapest_cimpontok.tsv'
def tel(x): x = re.sub(r'\D', '', str(x or '')); return x if len(x) >= 4 else ''
def nevk(x):
    x = unicodedata.normalize('NFKD', str(x or '').lower()).encode('ascii', 'ignore').decode()
    x = re.sub(r'^(dr|ozv|ifj|id)\.?\s+', '', x); w = re.findall(r'[a-z]{3,}', x); return ' '.join(w[:2]) if len(w) >= 2 else ''
A['tk'] = A.tel.map(tel); A['nk'] = A.nev.map(nevk); A['h'] = A.hsz
nf = A.groupby(['ev', 'nk']).size(); A['nk'] = [k if k and nf.get((y, k), 0) <= 2 else '' for y, k in zip(A.ev, A.nk)]   # csak ritka név
A['ker'] = A.ker.fillna('').astype(str).str.strip().str.upper().replace({'NAN': ''})
A['grp'] = A.ker + '|' + A.uk
A['kor'] = np.select([A.ev < 1930, A.ev < 1950], ['1930_elott', '1930_1949'], '1950')
# --- OSM
P = pd.read_csv(OSM, sep='\t', dtype=str, usecols=['@lat', '@lon', 'addr:street', 'addr:housenumber', 'addr:postcode'])
P['hn'] = pd.to_numeric(P['addr:housenumber'].str.extract(r'^(\d+)')[0], errors='coerce')
P = P.dropna(subset=['addr:street']); P['lat'] = P['@lat'].astype(float); P['lon'] = P['@lon'].astype(float)
P['mk'] = pd.to_numeric(P['addr:postcode'].str.extract(r'^1(\d\d)\d$')[0], errors='coerce')
HN = P.dropna(subset=['hn']).groupby('addr:street').hn.apply(lambda s: set(s.astype(int)))
PT = {(u, int(h)): (la, lo) for u, h, la, lo in zip(P['addr:street'], P.hn, P.lat, P.lon) if h == h}
PTK = {(u, int(h)): int(k) for u, h, k in zip(P['addr:street'], P.hn, P.mk) if h == h and k == k}
UK = P.dropna(subset=['mk']).groupby('addr:street').mk.apply(lambda s: set(s.astype(int)))
CEN = P.groupby('addr:street')[['lat', 'lon']].mean()
# --- ismert állapot
A['mai'] = np.where((A.pont != 'nincs') & A.mai_utca.notna() & (A.mai_utca.astype(str).str.len() > 1), A.mai_utca, None)
A['mod'] = np.where(A.mai.notna(), 'eredeti', None)
K109 = json.load(open('/mnt/user-data/uploads/AI_BP_TELEFON/03_kod/109_konkordancia.json'))
def utk(x):
    x = re.sub(r'^[^A-ZÁÉÍÓÖŐÚÜŰ]*', '', x or ''); x = re.sub(r'^([IVXLÍ]\.?|[A-Z])\s+(?=[A-ZÁÉÍÓÖŐÚÜŰ])', '', x)
    return unicodedata.normalize('NFKD', x.lower()).encode('ascii', 'ignore').decode().replace('cz', 'c')
m = A.mai.isna()
k109 = [K109.get(f'{k}|{utk(u)}') or K109.get(f'|{utk(u)}') for k, u in zip(A.loc[m, 'ker'], A.loc[m, 'utca_nyers'].astype(str))]
A.loc[m, 'mai'] = [v[0] if v else None for v in k109]; A.loc[m & A.mai.notna(), 'mod'] = 'k109'
# --- korabeli kerület → megengedett mai kerületek, a lokalizált tételekből tanulva (≥ 1%, ≥ 5 tétel)
c = collections.Counter()
for kor, k, mai, h in zip(A.kor, A.ker, A.mai, A.h):
    if mai and k and h == h and (mai, int(h)) in PTK: c[(kor, k, PTK[(mai, int(h))])] += 1
tot = collections.Counter(); [tot.update({(a, b): v}) for (a, b, _), v in c.items()]
ALLOW = collections.defaultdict(set)
for (kor, k, mk), v in c.items():
    if v >= 5 and v >= .01 * tot[(kor, k)]: ALLOW[(kor, k)].add(mk)
def kerok(kor, k, mai, hs):
    if not k or (kor, k) not in ALLOW: return True
    ks = {PTK[(mai, h)] for h in hs if (mai, h) in PTK} or UK.get(mai, set())
    return bool(ks & ALLOW[(kor, k)]) if ks else True
def szavaz(un, known, kizart_grp=False):
    ISM = collections.defaultdict(collections.Counter)
    for ident in ('tk', 'nk'):
        kk = known[known[ident] != '']
        for i, h, mai, ev, g in zip(kk[ident], kk.h, kk.mai, kk.ev, kk.grp): ISM[(ident, i, int(h))][(mai, ev, g)] += 1
    SZ = collections.defaultdict(collections.Counter); IDS = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in un.itertuples():
        for ident in ('tk', 'nk'):
            v = getattr(r, ident)
            if not v or (ident, v, int(r.h)) not in ISM: continue
            cand = collections.Counter()
            for (mai, ev, g), n in ISM[(ident, v, int(r.h))].items():
                if abs(ev - r.ev) <= 13 and not (kizart_grp and g == r.grp): cand[mai] += n
            if cand:
                mai = cand.most_common(1)[0][0]; SZ[r.grp][mai] += 1; IDS[r.grp][mai].add(ident + v)
    out = {}
    hs_by = un.groupby('grp').h.apply(lambda s: set(s.dropna().astype(int)))
    kor_by = un.groupby('grp').kor.agg(lambda s: s.value_counts().index[0])
    for g, cc in SZ.items():
        if not g.split('|')[0]: continue          # kerületjel nélküli csoport önállóan nem dönthető el (több azonos nevű utca / körútszakasz)
        mai, db = cc.most_common(1)[0]; t = sum(cc.values()); nid = len(IDS[g][mai])
        if nid < 3 or db < .7 * t: continue
        hs = hs_by[g]
        if mai in HN:
            ov = len(hs & HN[mai]) / max(1, len(hs))
            if len(hs) < 3 or ov < .5: continue
        else: ov = None
        if not kerok(kor_by[g], g.split('|')[0], mai, hs): continue
        out[g] = dict(mai_utca=mai, szavazat=db, osszes=t, kulonbozo_elofizeto=nid, hazszam_atfedes=None if ov is None else round(ov, 2))
    return out
# --- 1) visszatartásos ellenőrzés: ismert (lokalizált) utcacsoportokat „elrejtünk”, és megnézzük, a szavazás visszaadja-e a valódi mai utcát
known_all = A[A.mai.notna() & A.h.notna()]
gs = known_all.groupby('grp').size(); cand = [g for g in gs[gs >= 8].index if g.split('|')[1] and len(g.split('|')[1]) >= 3]
random.seed(14); hold = set(random.sample(cand, min(600, len(cand))))
truth = known_all[known_all.grp.isin(hold)].groupby('grp').mai.agg(lambda s: s.value_counts().index[0])
pred = szavaz(known_all[known_all.grp.isin(hold)], known_all[~known_all.grp.isin(hold)])
ok = sum(1 for g, v in pred.items() if v['mai_utca'] == truth[g])
V = dict(visszatartott_csoport=len(hold), feloldott=len(pred), helyes=ok, pontossag=round(ok / max(1, len(pred)), 3), lefedes=round(len(pred) / len(hold), 3),
         hibak=[(g, pred[g]['mai_utca'], truth[g]) for g in pred if pred[g]['mai_utca'] != truth[g]][:15])
print('ELLENŐRZÉS', V)
# --- 2) éles futás
# 0. lépés – önkonzisztencia: ha ugyanaz a (kerület, utcakulcs) más kötetekben már lokalizált (≥ 5 tétel, ≥ 80% egy mai utcára), a lokalizálatlan tételei is oda kerülnek
kn = A[A.mai.notna() & (A.uk.str.len() >= 3) & (A.ker != '')].groupby('grp').mai.agg(['size', lambda s: s.value_counts().index[0], lambda s: s.value_counts(normalize=True).iloc[0]])
kn.columns = ['n', 'mai', 'sh']; ONK = kn[(kn.n >= 5) & (kn.sh >= .8)].mai.to_dict()
A['gk'] = A.grp + '|' + A.kor          # korszakon belül (1930 előtt / 1930–49 / 1950): egy név más-más utcát is jelölhetett (pl. Kerepesi út 1906 előtt és után)
kn2 = A[A.mai.notna() & (A.uk.str.len() >= 3) & (A.ker != '')].groupby('gk').mai.agg(['size', lambda s: s.value_counts().index[0], lambda s: s.value_counts(normalize=True).iloc[0]])
kn2.columns = ['n', 'mai', 'sh']; ONK = kn2[(kn2.n >= 5) & (kn2.sh >= .8)].mai.to_dict()
mm = A.mai.isna() & A.gk.isin(ONK); A.loc[mm, 'mai'] = A.loc[mm, 'gk'].map(ONK); A.loc[mm, 'mod'] = 'n014_onkonzisztencia'
print('önkonzisztencia', int(mm.sum()))
KONK = {}; UTK = []
for kor in range(1, 8):
    known = A[A.mai.notna() & A.h.notna()]
    un = A[A.mai.isna() & A.h.notna() & (A.uk.str.len() >= 3)]
    res = szavaz(un, known)
    for g, v in list(res.items()):
        if g in kn.index and kn.at[g, 'n'] >= 5 and kn.at[g, 'mai'] != v['mai_utca']:      # ütközik a csoport már ismert feloldásával
            UTK.append(dict(csoport=g, javasolt=v['mai_utca'], ismert=kn.at[g, 'mai'], ismert_n=int(kn.at[g, 'n']))); del res[g]; continue
        v['kor'] = kor; KONK[g] = v
        A.loc[A.mai.isna() & (A.grp == g), ['mai', 'mod']] = [v['mai_utca'], f'n014_kor{kor}']
    bykey = collections.defaultdict(set)
    for g, v in KONK.items(): bykey[g.split('|', 1)[1]].add(v['mai_utca'])
    for k, s in bykey.items():
        if len(s) == 1:
            mm = A.mai.isna() & (A.ker == '') & (A.uk == k)
            if mm.any(): A.loc[mm, ['mai', 'mod']] = [next(iter(s)), f'n014_kor{kor}_kerulet_nelkul']
    print('kör', kor, 'új sor', len(res), 'lokalizálatlan', int(A.mai.isna().sum()))
    if not res: break
# --- 3) névhasonlóság a mai utcanévvel (változatlan, csak másként írt vagy OCR-torzult nevek: pl. Felsőerdősor → Felső erdősor), kerületi és házszám-ellenőrzéssel
from rapidfuzz import fuzz
sys_ukey = __import__('importlib').import_module('N014a_alapallapot') if False else None
def ukey(s):
    s = unicodedata.normalize('NFKD', str(s).lower()).encode('ascii', 'ignore').decode().replace('cz', 'c'); s = re.sub(r'[^a-z ]', ' ', s)
    s = re.sub(r'\b(utca|utcza|uteza|u|ut|utja|ucca|korut|krt|ter|tere|rakpart|rkp|sor|koz|fasor|lejto|setany|dulo|lepcso|part|ntca|ulca)\b', ' ', s)
    return re.sub(r'\s+', '', s)
def tipus(s):
    s = unicodedata.normalize('NFKD', str(s).lower()).encode('ascii', 'ignore').decode()
    for p, t in [(r'\b(ter|tere)\b|-ter\b', 'T'), (r'korut|krt', 'K'), (r'rakpart|rkp', 'R'), (r'(fa)?sor\b', 'S'), (r'\bkoz\b|-koz\b', 'Z'), (r'bazar', 'Z')]:
        if re.search(p, s): return t
    return 'U'
OK_ = collections.defaultdict(list)
for u in HN.index:
    if len(ukey(u)) >= 4: OK_[(ukey(u), tipus(u))].append(u)
OKEYS = list(OK_)
def nevhas(un):
    out = {}
    hs_by = un.groupby('grp').h.apply(lambda s: set(s.dropna().astype(int))); kor_by = un.groupby('grp').kor.agg(lambda s: s.value_counts().index[0])
    for g in hs_by.index:
        k, key = g.split('|', 1)
        if not k or len(key) < 5: continue
        tv = A.loc[A.grp == g, 'utca_nyers'].astype(str).map(tipus).value_counts(normalize=True)   # a csoport összes alakjából (OCR-hibás alakoknál a típus elveszhet)
        tp = next((t for t, v in tv.items() if t != 'U' and v >= .3), 'U')
        kor_ = kor_by[g]; hs = hs_by[g]
        if len(hs) < 3: continue
        best = []
        for ok, otp in OKEYS:
            if otp != tp: continue
            sc = fuzz.ratio(key, ok)
            if sc < 90 and not (len(key) >= 7 and key in ok): continue
            for mai in OK_[(ok, otp)]:
                if not kerok(kor_, k, mai, hs): continue
                ov = len(hs & HN[mai]) / len(hs)
                if ov >= .5: best.append((sc, ov, mai))
        if not best: continue
        best.sort(reverse=True)
        if len(best) > 1 and best[1][0] == best[0][0] and best[1][2] != best[0][2]: continue      # nem egyértelmű
        out[g] = dict(mai_utca=best[0][2], nevhasonlosag=best[0][0], hazszam_atfedes=round(best[0][1], 2))
    return out
hold_un = known_all[known_all.grp.isin(hold)]
pr2 = nevhas(hold_un); ok2 = sum(1 for g, v in pr2.items() if v['mai_utca'] == truth[g])
V2 = dict(feloldott=len(pr2), helyes=ok2, pontossag=round(ok2 / max(1, len(pr2)), 3), hibak=[(g, pr2[g]['mai_utca'], truth[g]) for g in pr2 if pr2[g]['mai_utca'] != truth[g]][:15])
print('NÉVHASONLÓSÁG – ELLENŐRZÉS', V2)
un = A[A.mai.isna() & A.h.notna() & (A.uk.str.len() >= 3)]
NH = nevhas(un)
for g, v in NH.items():
    A.loc[A.mai.isna() & (A.grp == g), ['mai', 'mod']] = [v['mai_utca'], 'n014_nevhasonlosag']; v['modszer'] = 'nevhasonlosag'; KONK[g] = v
print('névhasonlóság: új sor', len(NH), 'lokalizálatlan', int(A.mai.isna().sum()))
for v in KONK.values(): v.setdefault('modszer', 'elofizeto_folytonossag')
new = A['mod'].astype(str).str.startswith('n014') | (A['mod'] == 'k109')
print('elvetett ütközések', len(UTK), UTK[:12])
def pont(mai, h):
    if h == h and (mai, int(h)) in PT: return PT[(mai, int(h))] + ('hazszam',)
    if h == h and HN.get(mai):
        hh = int(h); cc = [x for x in HN[mai] if x % 2 == hh % 2] or list(HN[mai]); b = min(cc, key=lambda x: abs(x - hh))
        return PT[(mai, b)] + ('hazszam_kozeli',)
    if mai in CEN.index: return (CEN.at[mai, 'lat'], CEN.at[mai, 'lon'], 'utca_kozep')
    return (None, None, 'nincs_osm')
pp = [pont(a, b) for a, b in zip(A.loc[new, 'mai'], A.loc[new, 'h'])]
A.loc[new, 'lat_uj'] = [p[0] for p in pp]; A.loc[new, 'lon_uj'] = [p[1] for p in pp]; A.loc[new, 'pont_uj'] = [p[2] for p in pp]
A['pont_vegso'] = np.where(new, A.pont_uj, A.pont)
ST = dict(ellenorzes=V, ellenorzes_nevhasonlosag=V2, onkonzisztencia=int((A['mod'] == 'n014_onkonzisztencia').sum()), utkozes_elvetve=UTK, k109_potolt=int((A['mod'] == 'k109').sum()), n014_potolt=int(A['mod'].astype(str).str.startswith('n014').sum()), konkordancia_sor=len(KONK),
          pontossag_uj=A.loc[A['mod'].astype(str).str.startswith('n014')].pont_uj.value_counts().to_dict(),
          megengedett_kerulet={f'{a}|{b}': sorted(v) for (a, b), v in ALLOW.items()})
R = []
for y, g in A.groupby('ev'):
    n = len(g); lok0 = (g.pont != 'nincs').sum(); k1 = ((g['mod'] == 'k109') & (g.pont_uj != 'nincs_osm')).sum()
    lok1 = (~g.pont_vegso.isin(['nincs', 'nincs_osm'])).sum()
    R.append(dict(ev=y, budapest=n, eredeti=int(lok0), honlapi_allapot=int(lok0 + k1), uj=int(lok1), hazszam_eredeti=int((g.pont == 'hazszam').sum()), hazszam_uj=int((g.pont_vegso == 'hazszam').sum())))
R = pd.DataFrame(R)
for cc in ['eredeti', 'honlapi_allapot', 'uj', 'hazszam_eredeti', 'hazszam_uj']: R[cc + '_%'] = (100 * R[cc] / R.budapest).round(1)
print(R.to_string(index=False)); ST['kotetenkent'] = R.to_dict('records')
KT = []
for g, v in KONK.items():
    s = A[A.grp == g]
    KT.append(dict(kerulet=g.split('|')[0], utcakulcs=g.split('|')[1], korabeli_alak=s.utca_nyers.value_counts().index[0], evek=','.join(map(str, sorted(s.ev.unique()))),
                   tetel=len(s), **v, ellenorizve=''))
KT = pd.DataFrame(KT).sort_values('tetel', ascending=False); KT.to_csv('/home/claude/N014/N014_atnevezes_konkordancia.csv', sep=';', index=False)
rest = A[A.pont_vegso.isin(['nincs', 'nincs_osm']) & (A.uk.str.len() >= 3)]
RL = rest.groupby('grp').agg(tetel=('ev', 'size'), evek=('ev', lambda s: ','.join(map(str, sorted(set(s))))), korabeli_alak=('utca_nyers', lambda s: s.value_counts().index[0]),
                             hazszamok=('h', lambda s: ','.join(str(int(x)) for x in sorted(set(s.dropna()))[:12]))).sort_values('tetel', ascending=False).reset_index()
RL.to_csv('/home/claude/N014/N014_maradek_utcak.csv', sep=';', index=False)
ST.update(maradek_utcacsoport=len(RL), maradek_tetel=int(RL.tetel.sum()), maradek_top100=int(RL.tetel.head(100).sum()), maradek_top300=int(RL.tetel.head(300).sum()))
A.to_pickle('/home/claude/N014/out_feloldott.pkl')
U = A[new & ~A.pont_vegso.isin(['nincs_osm'])][['ev', 'id', 'ker', 'cim', 'nev', 'tel', 'mai', 'lat_uj', 'lon_uj', 'pont_uj', 'mod']]
U.rename(columns={'mai': 'mai_utca', 'lat_uj': 'lat', 'lon_uj': 'lon', 'pont_uj': 'geo_pontossag', 'mod': 'feloldas'}).to_csv('/home/claude/N014/N014_uj_lokalizaciok_BELSO.csv', sep=';', index=False)
json.dump(ST, open('/home/claude/N014/N014_stat.json', 'w'), ensure_ascii=False, indent=1, default=int)
print({k: v for k, v in ST.items() if k not in ('kotetenkent', 'megengedett_kerulet', 'ellenorzes')})
pd.set_option('display.width', 250)
print(KT.head(45)[['kerulet', 'korabeli_alak', 'evek', 'tetel', 'mai_utca', 'kulonbozo_elofizeto', 'hazszam_atfedes']].to_string(index=False))
