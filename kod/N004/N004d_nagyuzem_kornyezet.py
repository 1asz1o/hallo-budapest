# N004d – a 054-es „kisvállalkozások a nagyüzemek körül” próba megismétlése az 1936-os szaknévsorral, azonos eljárással 1929-re is
import json, math, re
import pandas as pd, numpy as np
from scipy.spatial import cKDTree
OUT = '/home/claude/N004/'; BASE = '/mnt/user-data/uploads/AI_BP_TELEFON/'
CORP = r'r\.?\s?-?t\.|\brt\b|részvénytársaság|r\.-t|\bkft|bank\b|takarékpénztár|szövetkezet|társaság|\bbt\b|és tsa|és társa'
PLANT = r'gyár|gyar\b|művek|müvek|malom|serfőz|hajógyár|öntöde|téglagyár|cementgyár|fűrésztelep|gőzfűrész|szeszgyár|vágóhíd|telep\b|üzem'
IND = ['Gép-, vas- és fémipar', 'Építőipar, építőanyag', 'Textil, ruházat, divat', 'Élelmiszeripar és -kereskedelem', 'Vegyipar, olaj, festék',
       'Fa- és bútoripar', 'Elektromos ipar, rádió, telefon', 'Bőr- és cipőipar', 'Papír, nyomda, sajtó, könyv', 'Közlekedés, jármű, szállítás']
def load(ev):
    if ev == 1929:
        d = pd.read_csv(BASE + '07_szaknevsor/037_BPTEL_1929_szaknevsor_tetelek.csv', sep=';', dtype=str)
        d['txt'] = (d.nev.fillna('') + ' ' + d.leiras.fillna('')).str.lower()
        d['lat'] = pd.to_numeric(d.geo_lat, errors='coerce'); d['lon'] = pd.to_numeric(d.geo_lon, errors='coerce')
        d['ker'] = d.geo_kerulet.fillna(d.kerulet)
    else:
        d = pd.read_csv(BASE + '07_szaknevsor/183_BPTEL_1936_szaknevsor_tetelek.csv', sep=';', dtype=str)
        S = json.load(open(BASE + '08_honlap/hallo-budapest/data/elofizetok_1936.json')); M = S['mezok']
        T = pd.DataFrame(S['tetelek'], columns=M).set_index('id')
        d = d[d.kapcs_id.notna()].copy()
        d['lat'] = d.kapcs_id.map(T.lat); d['lon'] = d.kapcs_id.map(T.lon)
        d['ker'] = d.kapcs_id.map(T.cim).str.extract(r'^([IVX]+)\.')[0]
        d['txt'] = (d.nev.fillna('') + ' ' + d.szoveg.fillna('') + ' ' + d.kapcs_id.map(T.nev).fillna('')).str.lower()
    d = d[d.lat.notna() & d.agazat.notna() & (d.agazat != 'Besorolatlan')].copy()
    d['x'] = (d.lon - 19.05) * 75500; d['y'] = (d.lat - 47.5) * 111200
    return d
ST = {}
for ev in (1929, 1936):
    SZ = load(ev)
    SZ['corp'] = SZ.txt.str.contains(CORP); SZ['plant'] = SZ.txt.str.contains(PLANT)
    anch = SZ[SZ.corp & SZ.plant & SZ.agazat.isin(IND) & ~SZ.ker.isin(['IV', 'V'])].copy()
    anch['k'] = anch.lat.round(4).astype(str) + anch.lon.round(4).astype(str); anch = anch.drop_duplicates('k')
    small = SZ[~SZ.corp & ~SZ.plant].copy()
    sx = np.c_[small.x, small.y]; ax_ = np.c_[anch.x, anch.y]
    # a sűrűségi küszöb (054: 150 kisvállalkozás 400 m-en belül) a kisvállalkozások számával arányosan skálázva
    kus = 150 * len(small) / ST.get(1929, {}).get('kisvallalkozas', len(small)) if ev != 1929 else 150
    dens = cKDTree(sx).query_ball_point(ax_, 400, return_length=True)
    anch['tipus'] = np.where(dens >= kus, 'belso', 'kulso')
    st = dict(szaknevsor_geokodolt=len(SZ), kisvallalkozas=len(small), horgony=len(anch), kuszob=round(kus, 1), tipus=anch.tipus.value_counts().to_dict())
    for mode in ('kulso', 'belso'):
        A = anch[anch.tipus == mode]; rows = []
        for ag in IND:
            a = A[A.agazat == ag]
            if len(a) < 4: continue
            d_, _ = cKDTree(np.c_[a.x, a.y]).query(sx, k=1)
            inner = d_ <= 400; ring = (d_ > 400) & (d_ <= 1500); p0 = inner.sum() / max(inner.sum() + ring.sum(), 1)
            for sag, sub in small.groupby('agazat'):
                idx = small.index.get_indexer(sub.index); k = int(inner[idx].sum()); n = int(k + ring[idx].sum())
                if n < 15: continue
                rows.append(dict(horgony=ag, horgony_n=len(a), kis_agazat=sag, belso=k, n=n, lift=round((k / n) / p0, 2), z=round((k - n * p0) / math.sqrt(n * p0 * (1 - p0)), 1)))
        st[mode] = rows
        # összesítő: a kiszolgáló gyűrű ágazatai és a szabadfoglalkozásúak minden külső horgony körül (054, 2. pont)
        if len(A) >= 4:
            d_, _ = cKDTree(np.c_[A.x, A.y]).query(sx, k=1)
            inner = d_ <= 400; ring = (d_ > 400) & (d_ <= 1500); p0 = inner.sum() / max(inner.sum() + ring.sum(), 1)
            agg = {}
            for sag, sub in small.groupby('agazat'):
                idx = small.index.get_indexer(sub.index); k = int(inner[idx].sum()); n = int(k + ring[idx].sum())
                if n >= 30: agg[sag] = dict(n=n, lift=round((k / n) / p0, 2), z=round((k - n * p0) / math.sqrt(n * p0 * (1 - p0)), 1))
            st[mode + '_osszes_horgony'] = agg
    ST[ev] = st
    print(ev, {k: v for k, v in st.items() if k not in ('kulso', 'belso', 'kulso_osszes_horgony', 'belso_osszes_horgony')})
for mode in ('kulso', 'belso'):
    a = pd.DataFrame(ST[1929].get(mode + '_osszes_horgony', {})).T; b = pd.DataFrame(ST[1936].get(mode + '_osszes_horgony', {})).T
    C = a[['lift', 'z']].join(b[['lift', 'z']], lsuffix='29', rsuffix='36', how='inner').sort_values('lift29')
    print(mode); print(C.to_string())
    ST[f'osszevetes_{mode}'] = C.to_dict('index')
json.dump(ST, open(OUT + 'N004d_stat.json', 'w'), ensure_ascii=False, indent=1, default=int)
