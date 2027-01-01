# N016d – kötetenkénti új geokódolt tételtáblák (…_geokodolt_N016.csv): az eredeti oszlopok mellett a javított/pótolt koordináta, pontosság,
# mai utcanév és a feloldás módja. Ez a honlapi tételtáblák újraépítésének bemenete; az eredeti táblák változatlanok maradnak.
import pandas as pd, numpy as np, json
G = '/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/'
FN = {1906: '1906/068_BPTEL_1906-11_geokodolt.csv', 1917: '1917/075_BPTEL_1917_geokodolt.csv', 1929: '035_BPTEL_1929-05_geokodolt.csv', 1936: '1936/077_BPTEL_1936_geokodolt.csv',
      1945: '1945/196_BPTEL_1945_geokodolt.csv', 1946: '1946/196_BPTEL_1946_geokodolt.csv', 1947: '1947/196_BPTEL_1947_geokodolt.csv', 1948: '1948/077_BPTEL_1948_geokodolt.csv',
      1949: '1949/077_BPTEL_1949_geokodolt.csv', 1950: '1950/077_BPTEL_1950_geokodolt.csv'}
A = pd.read_pickle('out_a.pkl')
chg = A['mod'].astype(str).ne('eredeti') & ~A.pont_vegso.isin(['nincs', 'nincs_osm']) & A.lat_uj.notna()
S = []
for y, f in FN.items():
    d = pd.read_csv(G + f, sep=';', dtype=str, low_memory=False)
    key = d['id'] if 'id' in d else pd.Series(range(len(d))).astype(str)
    a = A[(A.ev == y) & chg]
    # (az 1929-es táblában 2 ismétlődő azonosító van; mindkét sor ugyanazt az értéket kapja)
    m = dict(zip(a['id'].astype(str), a.index))
    ix = key.map(m)
    hit = ix.notna()
    for c in ['lat_N016', 'lon_N016', 'geo_pontossag_N016', 'mai_utca_N016', 'feloldas_N016']: d[c] = ''
    sel = ix[hit].astype(int).values
    d.loc[hit, 'lat_N016'] = A.loc[sel, 'lat_uj'].round(7).astype(str).values
    d.loc[hit, 'lon_N016'] = A.loc[sel, 'lon_uj'].round(7).astype(str).values
    d.loc[hit, 'geo_pontossag_N016'] = A.loc[sel, 'pont_vegso'].values
    d.loc[hit, 'mai_utca_N016'] = A.loc[sel, 'mai'].fillna('').values
    d.loc[hit, 'feloldas_N016'] = A.loc[sel, 'mod'].values
    out = f'geo_v2/{f.split("/")[-1].replace("_geokodolt.csv", "_geokodolt_N016.csv")}'
    d.to_csv(out, sep=';', index=False)
    S.append(dict(ev=y, tetel=len(d), modositott=int(hit.sum()), varhato=int(len(a)), fajl=out))
print(pd.DataFrame(S).to_string(index=False)); json.dump(S, open('N016_stat_d.json', 'w'), ensure_ascii=False, indent=1)
