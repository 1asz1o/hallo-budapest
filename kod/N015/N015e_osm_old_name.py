# N015e – az OpenStreetMap utcáinak old_name / alt_name címkéi mint átnevezési párok (régi név → mai név), kerületi és házszám-ellenőrzéssel
import pandas as pd, numpy as np, json, re, collections, sys
from rapidfuzz import fuzz, process
sys.argv = ['x']; exec(open('N015b_ocr_es_kerulet.py').read().split('def unres(D)')[0])     # fold, tipus, ukey, OSM-táblák, kerok
A = pd.read_pickle('out_d.pkl')
O = json.load(open('/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/osm/budapest_utcak.json'))['elements']
PAIR = collections.defaultdict(set)
for x in O:
    t = x.get('tags') or {}; nm = t.get('name')
    if not nm: continue
    for k in ('old_name', 'alt_name'):
        for v in str(t.get(k, '')).split(';'):
            v = v.strip()
            if len(v) > 3 and v != nm: PAIR[ukey(v) + '#' + tipus(v)].add(nm)
PAIR = {k: v for k, v in PAIR.items() if len(k.split('#')[0]) >= 4}
print('OSM régi-név párok', len(PAIR))
un = A[A.pont_vegso.isin(['nincs', 'nincs_osm', 'utca_idogep']) & (A.k.str.len() >= 4) & (A['mod'].astype(str) != 'eredeti')]
keys = list(PAIR); res = {}; LOG = []
for g, s in un.groupby('g2'):
    ker, kt = g.split('|', 1)
    b = process.extractOne(kt, keys, scorer=fuzz.ratio)
    if not b or b[1] < 92 or b[0].split('#')[1] != kt.split('#')[1]: continue
    hs = set(s.h.dropna().astype(int)); kor = s.kor.iloc[0]
    c = [m for m in PAIR[b[0]] if m in HN.index and kerok(kor, ker, m, hs)]
    if len(c) != 1: continue
    m = c[0]; ov = len(hs & HN[m]) / max(1, len(hs))
    if hs and ov < .5: continue
    res[g] = m; LOG.append(dict(csoport=g, alak=s.utca_nyers.value_counts().index[0], osm_regi_nev=b[0], mai_utca=m, tetel=len(s), hazszam_atfedes=round(ov, 2)))
for g, m in res.items():
    for i in A.index[A.g2.eq(g) & A.pont_vegso.isin(['nincs', 'nincs_osm', 'utca_idogep']) & (A['mod'].astype(str) != 'eredeti')]:
        h = A.at[i, 'h']
        if h == h and (m, int(h)) in PT: (la, lo), p = PT[(m, int(h))], 'hazszam'
        else:
            cc = [x for x in HN[m] if h == h and x % 2 == int(h) % 2] or list(HN[m]); bb = min(cc, key=lambda x: abs(x - (int(h) if h == h else 0)))
            (la, lo), p = PT[(m, bb)], 'hazszam_kozeli'
        A.loc[i, ['mai', 'mod', 'lat_uj', 'lon_uj', 'pont_uj', 'pont_vegso']] = [m, 'n015_osm_regi_nev', la, lo, p, p]
L = pd.DataFrame(LOG).sort_values('tetel', ascending=False) if LOG else pd.DataFrame()
L.to_csv('N015_osm_regi_nev_feloldasok.csv', sep=';', index=False); print(L.head(40).to_string())
A.to_pickle('out_e.pkl')
