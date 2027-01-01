# N016b – az 1926/1931/1942-es házjegyzékek → 1933-as ház kapcsolásának ellenőrzése: egyezik-e a két ház utcája
# (azonos név, vagy a telefonkönyvekből ismert átnevezés: mindkét név ugyanarra a mai utcára oldódik fel)
import pandas as pd, numpy as np, re, json, collections, unicodedata
from rapidfuzz import fuzz
src = open('/home/claude/N015/N015b_ocr_es_kerulet.py').read(); i = src.index('def fold'); j = src.index("A['k']"); exec(src[i:j])
I = '/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/'
A = pd.read_pickle('/home/claude/N015/out_d.pkl')
A['kk'] = A.utca_nyers.map(lambda s: ukey(s) + '#' + tipus(s))
TM = A[A.mai.notna() & (A.ker != '')].groupby(['ker', 'kk']).mai.agg(lambda s: s.value_counts().index[0]).to_dict()      # telefonkönyvi feloldás (kerület, kulcs) → mai utca
TMk = A[A.mai.notna()].groupby('kk').mai.agg(lambda s: s.value_counts().index[0]).to_dict()
H = pd.read_csv(I + '048_haztulajdonosok_1933.csv', sep=';', dtype=str).drop_duplicates('haz_id').set_index('haz_id')
def hn(x):
    m = re.match(r'\s*(\d+)', str(x or '')); return int(m.group(1)) if m else None
R = []; OUT = {}
for ev, f, sep in [(1926, '177_haztulajdonosok_1926.csv', ';'), (1931, '174_hazjegyzek_1931.csv', ';'), (1942, '172_ingatlanok_1942.csv', ',')]:
    d = pd.read_csv(I + f, sep=sep, dtype=str).drop_duplicates('haz_id')
    d = d[d.haz1933.isin(H.index)].copy()
    j = H.loc[d.haz1933]
    d['u33'] = j.utca.values; d['k33'] = j.kerulet.values; d['h33'] = j.hazszam.map(hn).values; d['mai33'] = j.mai_utca.values
    d['ka'] = d.utca.map(lambda s: ukey(s) + '#' + tipus(s)); d['kb'] = d.u33.map(lambda s: ukey(s) + '#' + tipus(s))
    d['sim'] = [fuzz.ratio(a.split('#')[0], b.split('#')[0]) for a, b in zip(d.ka, d.kb)]
    ma = [TM.get((k, a)) or TMk.get(a) for k, a in zip(d.kerulet.fillna('').str.upper(), d.ka)]
    mb = [TM.get((k, b)) or TMk.get(b) for k, b in zip(d.k33.fillna('').str.upper(), d.kb)]
    d['mai_a'] = ma; d['mai_b'] = mb
    d['allapot'] = np.select([d.sim >= 85, (d.mai_a.notna()) & (d.mai_a == d.mai_b), d.mai_a.notna() & d.mai_b.notna()], ['azonos_nev', 'atnevezes_igazolt', 'elter_hibas'], 'elter_nem_eldontheto')
    d['hsz_egyezik'] = d.hazszam.map(hn).values == d.h33.values
    mod = d['kapcs_modszer'] if 'kapcs_modszer' in d else pd.Series('', index=d.index)
    t = pd.crosstab(mod.fillna('?'), d.allapot); print(ev); print(t)
    R.append(dict(ev=ev, kapcsolt=len(d), **{k: int(v) for k, v in d.allapot.value_counts().items()}))
    d[['haz_id', 'kerulet', 'utca', 'hazszam', 'haz1933', 'k33', 'u33', 'h33', 'sim', 'mai_a', 'mai_b', 'allapot', 'hsz_egyezik']].assign(kapcs_modszer=mod.values).to_csv(f'N016_hazkapcsolas_audit_{ev}.csv', sep=';', index=False)
print(pd.DataFrame(R).to_string(index=False))
json.dump(R, open('N016_stat_b.json', 'w'), ensure_ascii=False, indent=1)
# --- finomítás: a „hibásnak” látszó kapcsolás lehet saroktelek (egy helyrajzi szám, két utcai cím). Ha az 1933-as ház 100 m-en belül van
#     a régi név mai utcájának bármely címpontjától, saroktelek / szomszédos telek → elfogadható.
from scipy.spatial import cKDTree
G = '/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/'
P = pd.read_csv(G + 'osm/budapest_cimpontok.tsv', sep='\t', dtype=str, usecols=['@lat', '@lon', 'addr:street']).dropna()
P['x'] = P['@lon'].astype(float) * 75300; P['y'] = P['@lat'].astype(float) * 111200
TRs = {u: cKDTree(g[['x', 'y']].values) for u, g in P.groupby('addr:street')}
R2 = []
for ev in (1926, 1931, 1942):
    d = pd.read_csv(f'N016_hazkapcsolas_audit_{ev}.csv', sep=';', dtype=str)
    j = H.loc[d.haz1933]; lat = pd.to_numeric(j.lat, errors='coerce').values; lon = pd.to_numeric(j.lon, errors='coerce').values
    dist = []
    for a, la, lo, st in zip(d.mai_a, lat, lon, d.allapot):
        if st != 'elter_hibas' or a not in TRs or la != la: dist.append(np.nan); continue
        dist.append(TRs[a].query([lo * 75300, la * 111200])[0])
    d['tav_m'] = np.round(dist)
    d.loc[(d.allapot == 'elter_hibas') & (d.tav_m <= 100), 'allapot'] = 'saroktelek_valoszinu'
    d.to_csv(f'N016_hazkapcsolas_audit_{ev}.csv', sep=';', index=False)
    vc = d.allapot.value_counts(); R2.append(dict(ev=ev, kapcsolt=len(d), **{k: int(v) for k, v in vc.items()}))
    print(ev, pd.crosstab(d.kapcs_modszer.fillna('?'), d.allapot).loc[lambda x: x.sum(1) > 50])
print(pd.DataFrame(R2).to_string(index=False)); json.dump(R2, open('N016_stat_b.json', 'w'), ensure_ascii=False, indent=1)
