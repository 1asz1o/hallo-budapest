# N016a – geokódolási javítások: (1) a mai utcanév OSM-alakjának egyeztetése („nincs_osm”), (2) telefonkönyv–házjegyzék ütközések eldöntése
# név és utcatípus alapján, a telefonkönyvi tételek javítása, (3) az 1933-as házjegyzék hibás mai utcáinak és koordinátáinak javítása (új változat).
import pandas as pd, numpy as np, json, re, collections, sys
from rapidfuzz import fuzz, process
src = open('/home/claude/N015/N015b_ocr_es_kerulet.py').read().split('# ---------- visszatartásos próba')[0]
exec(src.replace("A = pd.read_pickle('/home/claude/N014/out_feloldott.pkl')", "A = pd.read_pickle('/home/claude/N015/out_d.pkl')"))
I = '/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/'
def pont(mai, h):
    if h == h and (mai, int(h)) in PT: return PT[(mai, int(h))] + ('hazszam',)
    if HN.get(mai):
        c = [x for x in HN[mai] if h == h and x % 2 == int(h) % 2] or list(HN[mai]); b = min(c, key=lambda x: abs(x - (int(h) if h == h else 0)))
        return PT[(mai, b)] + ('hazszam_kozeli',)
    if mai in CEN.index: return (CEN.at[mai, 'lat'], CEN.at[mai, 'lon'], 'utca_kozep')
    return (None, None, 'nincs_osm')
def kulcs(s): return ukey(s) + '#' + tipus(s)
ST = {}
# ---------- (1) a mai név OSM-alakja ----------
OSMNEV = collections.defaultdict(set)
for u in HN.index.union(CEN.index): OSMNEV[kulcs(u)].add(u)
m = A.pont_vegso.eq('nincs_osm') & A.mai.notna()
fix = 0
for i in A.index[m]:
    c = [u for u in OSMNEV.get(kulcs(A.at[i, 'mai']), ()) if kerok(A.at[i, 'kor'], A.at[i, 'ker'], u, {int(A.at[i, 'h'])} if A.at[i, 'h'] == A.at[i, 'h'] else set())]
    if len(c) != 1: continue
    la, lo, p = pont(c[0], A.at[i, 'h'])
    A.loc[i, ['mai', 'lat_uj', 'lon_uj', 'pont_uj', 'pont_vegso', 'mod']] = [c[0], la, lo, p, p, str(A.at[i, 'mod']) + '+n016_osmnev']; fix += 1
ST['osm_nevalak_javitva'] = fix; print('OSM-névalak', fix)
# ---------- (2) ütközések: korabeli kulcs → telefonkönyvi mai vs házjegyzéki mai ----------
H = pd.read_csv(I + '048_haztulajdonosok_1933.csv', sep=';', dtype=str)
H['kk'] = H.utca.map(kulcs); H['ker'] = H.kerulet.fillna('').str.strip().str.upper()
Hok = H[H.mai_utca.notna()]
JM = Hok.groupby(['ker', 'kk']).mai_utca.agg(lambda s: s.value_counts().index[0])
A['kk'] = A.utca_nyers.map(kulcs)
T = A[A.mai.notna() & A.kor.eq('1930_1949') & (A.ker != '')].groupby(['ker', 'kk']).mai.agg(lambda s: s.value_counts().index[0])
both = JM.index.intersection(T.index)
print('közös kulcs', len(both), 'JM', len(JM), 'T', len(T)); print([k for k in JM.index if 'mester' in k[1]][:5], [k for k in T.index if 'mester' in k[1]][:5])
D = []
for k in both:
    j, t = JM[k], T[k]
    if j == t: continue
    hist = Hok[(Hok.ker == k[0]) & (Hok.kk == k[1])].utca.value_counts().index[0]
    kh, th = ukey(hist), tipus(hist)
    sj = fuzz.ratio(kh, ukey(j)) + (15 if tipus(j) == th else 0); st = fuzz.ratio(kh, ukey(t)) + (15 if tipus(t) == th else 0)
    if st >= 100 and st - sj >= 15: dont = 'telefonkonyv'
    elif sj >= 100 and sj - st >= 15: dont = 'jegyzek'
    else: dont = 'forras_kell'
    n_t = int(((A.ker == k[0]) & (A.kk == k[1]) & (A.mai == t)).sum()); n_h = int(((Hok.ker == k[0]) & (Hok.kk == k[1])).sum())
    D.append(dict(kerulet=k[0], korabeli_alak=hist, telefonkonyv_mai=t, jegyzek_mai=j, pont_telefonkonyv=st, pont_jegyzek=sj, dontes=dont, telefonkonyv_tetel=n_t, jegyzek_haz=n_h))
D = pd.DataFrame(D).sort_values('jegyzek_haz', ascending=False)
print(D.groupby('dontes')[['telefonkonyv_tetel', 'jegyzek_haz']].agg(['size', 'sum']))
ST['utkozes'] = {d: dict(eset=int(len(g)), telefonkonyv_tetel=int(g.telefonkonyv_tetel.sum()), jegyzek_haz=int(g.jegyzek_haz.sum())) for d, g in D.groupby('dontes')}
# (2a) telefonkönyvi tételek javítása, ahol a házjegyzék nyer
tj = 0
for r in D[D.dontes == 'jegyzek'].itertuples():
    ix = A.index[(A.ker == r.kerulet) & (A.kk == A.utca_nyers.map(kulcs) if False else (A.ker == r.kerulet) & (A.kk == kulcs(r.korabeli_alak)) & (A.mai == r.telefonkonyv_mai))]
    for i in ix:
        la, lo, p = pont(r.jegyzek_mai, A.at[i, 'h'])
        if p == 'nincs_osm': continue
        A.loc[i, ['mai', 'lat_uj', 'lon_uj', 'pont_uj', 'pont_vegso', 'mod']] = [r.jegyzek_mai, la, lo, p, p, str(A.at[i, 'mod']) + '+n016_javitas']; tj += 1
ST['telefonkonyv_tetel_javitva'] = tj; print('javított telefonkönyvi tétel', tj)
# (2b) 1933-as házjegyzék: új mai utca és koordináta, ahol a telefonkönyv nyer
H['mai_utca_N016'] = H.mai_utca; H['lat_N016'] = H.lat; H['lon_N016'] = H.lon; H['geo_pontossag_N016'] = H.geo_pontossag; H['javitas_N016'] = ''
hj = 0
for r in D[D.dontes == 'telefonkonyv'].itertuples():
    ix = H.index[(H.ker == r.kerulet) & (H.kk == kulcs(r.korabeli_alak)) & (H.mai_utca == r.jegyzek_mai)]
    for i in ix:
        h = pd.to_numeric(re.match(r'\s*(\d*)', str(H.at[i, 'hazszam'])).group(1) or 'nan', errors='coerce')
        la, lo, p = pont(r.telefonkonyv_mai, h)
        if p == 'nincs_osm': continue
        H.loc[i, ['mai_utca_N016', 'lat_N016', 'lon_N016', 'geo_pontossag_N016', 'javitas_N016']] = [r.telefonkonyv_mai, str(round(la, 7)), str(round(lo, 7)), p, f'{r.jegyzek_mai} → {r.telefonkonyv_mai}']; hj += 1
ST['hazjegyzek_tetel_javitva'] = hj; ST['hazjegyzek_haz_javitva'] = int(H.loc[H.javitas_N016 != ''].haz_id.nunique()); print('javított házjegyzék-tétel', hj, ST['hazjegyzek_haz_javitva'])
H.drop(columns=['kk', 'ker']).to_csv('048_haztulajdonosok_1933_N016.csv', sep=';', index=False)
D.to_csv('N016_utkozesek_dontes.csv', sep=';', index=False)
A.to_pickle('out_a.pkl'); json.dump(ST, open('N016_stat_a.json', 'w'), ensure_ascii=False, indent=1, default=int)
print(D[D.dontes == 'forras_kell'].head(30)[['kerulet', 'korabeli_alak', 'telefonkonyv_mai', 'jegyzek_mai', 'telefonkonyv_tetel', 'jegyzek_haz']].to_string())
