# 048b – adatrétegek közötti kapcsolódási potenciál + tulajdonos–bérlő keveredés
import sys, json, re, collections, sqlite3
sys.path.insert(0, '/home/claude/work/geo')
import match_osm as M
import pandas as pd, numpy as np
src = open('/home/claude/work/ing/048_adatbazis.py', encoding='utf-8').read()
ns = {}; exec("import re,json\n" + src[src.index("UIX ="):src.index("for r in R:\n    hs")], ns); cs = ns['clean_street']
con = sqlite3.connect('/home/claude/work/ing/048_hallo_budapest_1929-1933.gpkg')
T = pd.read_sql("select tetel_id,forras_id,tipus,nev,kerulet,utca,hazszam,agazat,lakas,dr,no,elofizeto_tipus,lat,lon,geo_pontossag from tetel", con)
H = pd.read_sql("select haz_id,kerulet,utca,hazszam,tulajdonos_nev,tulajdonos_tipus,tulajdonos_lakcim,szemely_kulcs,tetel_id_kapcsolt,kapcs_bizonyossag,amb_pengo,akb_pengo,emelet,rendeltetes,lat,lon,geo_pontossag,tetel_tipus from haztulajdonos", con)
KR = pd.read_sql("select * from kozjegyzoi_resztvevo", con)
H = H[H.tetel_tipus == 'ingatlan'].copy()
def hn_list(h):
    nums = [int(x) for x in re.findall(r'\d+', h or '')][:6]
    if len(nums) == 2 and nums[1] - nums[0] in (2, 4, 6) : nums = list(range(nums[0], nums[1] + 1, 2))
    return nums
# cím-kulcsok
addr = {}
for r in H.itertuples():
    k = M.nkey(cs(r.utca))
    for n in hn_list(r.hazszam): addr.setdefault((r.kerulet, k, n), r.haz_id)
geo = {}
for r in H[H.geo_pontossag == 'hazszam'].itertuples(): geo.setdefault((round(r.lat, 5), round(r.lon, 5)), r.haz_id)
Tb = T[(T.forras_id == 'TK1929B') & T.tipus.isin(['fo', 'al'])].copy()
def find(r):
    n = re.match(r'\d+', r.hazszam or '')
    if n and r.utca:
        h = addr.get((r.kerulet, M.nkey(cs(r.utca)), int(n.group())))
        if h: return h, 'cim'
    if r.geo_pontossag == 'hazszam' and r.lat == r.lat:
        h = geo.get((round(r.lat, 5), round(r.lon, 5)))
        if h: return h, 'koord'
    return None, ''
res = [find(r) for r in Tb.itertuples()]
Tb['haz_id'] = [x[0] for x in res]; Tb['haz_mod'] = [x[1] for x in res]
st = {}
st['telefon_tetel'] = len(Tb); st['telefon_hazhoz_kotve'] = int(Tb.haz_id.notna().sum()); st['kotes_mod'] = Tb.haz_mod.value_counts().to_dict()
hz = Tb.dropna(subset=['haz_id']).groupby('haz_id').size()
st['haz_telefonnal'] = int(hz.size); st['haz_osszes'] = len(H)
# bérlő = azonos ház, nem a tulajdonos, nem azonos vezetéknév
fold = ns.get('fold') or (lambda s: s)
import unicodedata
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
Hi = H.set_index('haz_id')
def sur(n):
    n = re.sub(r'^(?:(?:özv|dr|ifj|id|néhai|kk|br|gr|v|vitéz)\.?\s+)+', '', (n or '').strip(), flags=re.I)
    m = re.match(r"([A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű\-']{3,})", n); return fold(m.group(1)) if m else ''
P = Tb.dropna(subset=['haz_id']).copy()
P['tul_tipus'] = P.haz_id.map(Hi.tulajdonos_tipus); P['tul_kapcs'] = P.haz_id.map(Hi.tetel_id_kapcsolt)
P['azonos_nev'] = [sur(a) == sur(Hi.tulajdonos_nev[h]) for a, h in zip(P.nev, P.haz_id)]
P['tulajdonos_maga'] = (P.tetel_id == P.tul_kapcs) | P.azonos_nev
B = P[~P.tulajdonos_maga & (P.agazat != '')].copy()
st['berlo_ellenorzott'] = len(B); st['tulajdonos_vagy_rokon_a_cimen'] = int(P.tulajdonos_maga.sum())
# keveredési mátrix + kerületen belüli permutáció
obs = pd.crosstab(B.tul_tipus, B.agazat)
rng = np.random.default_rng(48); sims = []
for _ in range(1000):
    sh = B.agazat.copy()
    for k, idx in B.groupby('kerulet').groups.items(): sh.loc[idx] = rng.permutation(B.agazat.loc[idx].values)
    sims.append(pd.crosstab(B.tul_tipus, sh).reindex_like(obs).fillna(0).values)
S = np.array(sims); mu = S.mean(0); sd = S.std(0); sd[sd == 0] = 1
Z = pd.DataFrame((obs.values - mu) / sd, index=obs.index, columns=obs.columns)
LIFT = pd.DataFrame(obs.values / np.where(mu == 0, np.nan, mu), index=obs.index, columns=obs.columns)
sig = []
for t in obs.index:
    for a in obs.columns:
        if abs(Z.loc[t, a]) >= 3 and obs.loc[t, a] >= 10: sig.append(dict(tulajdonos=t, berlo_agazat=a, n=int(obs.loc[t, a]), lift=round(LIFT.loc[t, a], 2), z=round(Z.loc[t, a], 1)))
st['keveredes_szignifikans'] = sorted(sig, key=lambda x: -abs(x['z']))
st['keveredes_n'] = obs.to_dict()
# tulajdonosi ágazat × bérlő ágazat (telefonkönyvbe kötött tulajdonosok)
Ta = T.set_index('tetel_id').agazat
B['tul_agazat'] = B.tul_kapcs.map(lambda x: Ta.get(x, '') if x else '')
BB = B[B.tul_agazat != '']
st['tul_agazat_x_berlo_n'] = len(BB)
st['azonos_agazat_arany'] = round(float((BB.tul_agazat == BB.agazat).mean()), 3) if len(BB) else None
# várt azonos-ágazat arány (permutáció kerületen belül)
if len(BB):
    e = []
    for _ in range(1000):
        sh = BB.agazat.copy()
        for k, idx in BB.groupby('kerulet').groups.items(): sh.loc[idx] = rng.permutation(BB.agazat.loc[idx].values)
        e.append((BB.tul_agazat == sh).mean())
    st['azonos_agazat_vart'] = round(float(np.mean(e)), 3); st['azonos_agazat_z'] = round(float((st['azonos_agazat_arany'] - np.mean(e)) / np.std(e)), 1)
# ház-szintű összetétel: bérlők ágazati sokfélesége tulajdonostípus szerint
def shannon(s):
    p = s.value_counts(normalize=True); return float(-(p * np.log(p)).sum())
hd = B.groupby('haz_id').agg(n=('agazat', 'size'), H=('agazat', shannon), tip=('tul_tipus', 'first'))
st['haz_berlok_median_tipus'] = hd.groupby('tip').n.median().to_dict()
st['haz_sokfeleseg_atlag_tipus(n>=4)'] = hd[hd.n >= 4].groupby('tip').H.mean().round(2).to_dict()
# rétegek közti átfedés (személyek)
ks = set(H.szemely_kulcs.dropna())
tel_k = set(pd.read_sql('select szemely_id from szemely', con).szemely_id)
kj_k = set(KR.szemely_id[KR.szemely_id != ''])
st['szemelykulcs'] = dict(haztulajdonos=len(ks), telefon=len(tel_k), kozjegyzoi=len(kj_k), haz_x_tel=len(ks & tel_k), haz_x_kj=len(ks & kj_k), tel_x_kj=len(tel_k & kj_k), mindharom=len(ks & tel_k & kj_k))
# szaknévsor-cégek házai
SZ = T[T.forras_id == 'TK1929SZ']
st['szaknevsor_tetel'] = len(SZ)
json.dump(st, open('/home/claude/work/ing/048b_retegek.json', 'w'), ensure_ascii=False, indent=1, default=str)
Tb[['tetel_id', 'haz_id', 'haz_mod']].dropna().to_csv('/home/claude/work/ing/048b_telefon_haz.csv', sep=';', index=False)
B[['tetel_id', 'haz_id', 'kerulet', 'agazat', 'tul_tipus', 'tul_agazat']].to_csv('/home/claude/work/ing/048b_berlok.csv', sep=';', index=False)
for k in ['telefon_tetel','telefon_hazhoz_kotve','kotes_mod','haz_telefonnal','berlo_ellenorzott','tulajdonos_vagy_rokon_a_cimen','szemelykulcs','tul_agazat_x_berlo_n','azonos_agazat_arany','azonos_agazat_vart','azonos_agazat_z','haz_berlok_median_tipus','haz_sokfeleseg_atlag_tipus(n>=4)']: print(k, st.get(k))
for s in st['keveredes_szignifikans'][:30]: print(s)
# ---- bérlők ágazata × a ház bérjövedelem-ötöde (kerületen belüli permutáció) ----
H['ber'] = H.amb_pengo.fillna(0) + H.akb_pengo.fillna(0)
Hb = H[H.ber > 0].set_index('haz_id')
B2 = B[B.haz_id.isin(Hb.index)].copy(); B2['ber'] = B2.haz_id.map(Hb.ber)
B2['otod'] = pd.qcut(B2.ber.rank(method='first'), 5, labels=['1 legalsó','2','3','4','5 legfelső'])
obs2 = pd.crosstab(B2.agazat, B2.otod)
sims = []
for _ in range(1000):
    sh = B2.otod.copy()
    for k, idx in B2.groupby('kerulet').groups.items(): sh.loc[idx] = rng.permutation(B2.otod.loc[idx].values)
    sims.append(pd.crosstab(B2.agazat, sh).reindex_like(obs2).fillna(0).values)
S2 = np.array(sims); Z2 = pd.DataFrame((obs2.values - S2.mean(0)) / np.where(S2.std(0) == 0, 1, S2.std(0)), index=obs2.index, columns=obs2.columns)
L2 = pd.DataFrame(obs2.values / S2.mean(0), index=obs2.index, columns=obs2.columns)
st['berlo_x_berotod_n'] = len(B2)
st['berlo_x_berotod_lift'] = L2.round(2).to_dict(); st['berlo_x_berotod_z'] = Z2.round(1).to_dict()
st['berotod_hatarok_pengo'] = [float(B2.ber.quantile(q)) for q in (0.2, 0.4, 0.6, 0.8)]
json.dump(st, open('/home/claude/work/ing/048b_retegek.json', 'w'), ensure_ascii=False, indent=1, default=str)
pd.set_option('display.width', 250)
print(len(B2), st['berotod_hatarok_pengo']); print(Z2.round(1).to_string()); print(L2.round(2).to_string())
