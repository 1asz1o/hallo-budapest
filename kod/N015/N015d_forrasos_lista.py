# N015d – rövid, forrással ellátott kézi átnevezési lista a legnagyobb maradék csoportokra (az OSM-házszámpontokhoz kötve)
import pandas as pd, numpy as np, json, re
A = pd.read_pickle('out_c.pkl')
G = '/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/'
P = pd.read_csv(G + 'osm/budapest_cimpontok.tsv', sep='\t', dtype=str, usecols=['@lat', '@lon', 'addr:street', 'addr:housenumber'])
P['hn'] = pd.to_numeric(P['addr:housenumber'].str.extract(r'^(\d+)')[0], errors='coerce'); P = P.dropna(subset=['addr:street', 'hn'])
P['lat'] = P['@lat'].astype(float); P['lon'] = P['@lon'].astype(float); P['hn'] = P.hn.astype(int)
HN = P.groupby('addr:street').hn.apply(set); PT = {(u, h): (la, lo) for u, h, la, lo in zip(P['addr:street'], P.hn, P.lat, P.lon)}
L = [  # (kerületek, utcakulcs-minta, mai utca, forrás)
 (['V', 'XIII', ''], r'^sall?a[iy]', 'Tátra utca', 'Sallai Imre utca 1945–1992, ma Tátra utca (Angyalföldi Helytörténeti Gyűjtemény, museum-digital; Fortepan-leírások)'),
 (['I', 'II', ''], r'^monusill', 'Bem rakpart', 'Mónus Illés rakpart = Bem rakpart (Fortepan 1946/1948-as képleírások)'),
 (['V', ''], r'^kohar', 'Nagy Ignác utca', 'Koháry utca = Nagy Ignác utca (BFL Budapest-topográfia, hrsz. 24941)'),
 (['XI', ''], r'^szentimreh', 'Villányi út', 'Szent Imre herceg útja = Villányi út (Budapest Időgép 1937-es rétegének pontja)'),
 (['XI', ''], r'^nagyboldogas', 'Bartók Béla út', 'Nagyboldogasszony útja = Bartók Béla út (Budapest Időgép 1937-es rétegének pontja)'),
 (['I', 'II', 'XII', ''], r'^(malinovs|olasz)', 'Szilágyi Erzsébet fasor', 'Olasz fasor (1937) → Malinovszkij fasor (1945 után) → Szilágyi Erzsébet fasor (Időgép 1937-es pont; a fasor 1945 utáni neve)'),
 (['IV', 'V', ''], r'^esk[uü]', 'Szabad sajtó út', 'Eskü út = Szabad sajtó út (Időgép 1916/1937-es pont)'),
 (['VII', 'VI'], r'^r[oó]zsafer', 'Rózsa utca', 'Rózsa Ferenc utca = Rózsa utca (a VI. kerületi szakasz előfizetői folytonossággal is igazolt)'),
]
LOG = []
for kers, pat, mai, src in L:
    m = A.pont_vegso.isin(['nincs', 'nincs_osm', 'utca_idogep']) & A.ker.isin(kers) & A.k.str.match(pat) & A['mod'].astype(str).ne('eredeti')
    s = A[m]; hs = set(s.h.dropna().astype(int)); ov = len(hs & HN.get(mai, set())) / max(1, len(hs))
    LOG.append(dict(minta=pat, mai_utca=mai, tetel=len(s), hazszam_atfedes=round(ov, 2), forras=src))
    if ov < .5: continue
    for i in s.index:
        h = A.at[i, 'h']
        if h == h and (mai, int(h)) in PT: (la, lo), p = PT[(mai, int(h))], 'hazszam'
        else:
            c = [x for x in HN[mai] if h == h and x % 2 == int(h) % 2] or list(HN[mai]); b = min(c, key=lambda x: abs(x - (int(h) if h == h else 0)))
            (la, lo), p = PT[(mai, b)], 'hazszam_kozeli'
        A.loc[i, ['mai', 'mod', 'lat_uj', 'lon_uj', 'pont_uj', 'pont_vegso']] = [mai, 'n015_forrasos_lista', la, lo, p, p]
print(pd.DataFrame(LOG).to_string())
pd.DataFrame(LOG).to_csv('N015_forrasos_lista.csv', sep=';', index=False)
A.to_pickle('out_d.pkl')
