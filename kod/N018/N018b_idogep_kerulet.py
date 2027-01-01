# N018b – Időgép-találatok kerületi ellenőrzése és visszavezetése az N017 besorolásba
import pandas as pd, json, re
from shapely.geometry import shape, Point
G = '/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/'
POLY = {}
for y in [1906, 1917, 1929, 1936, 1948, 1949, 1950]:
    for f in json.load(open(G + f'kerulethatarok/keruletek_{y}.json'))['features']:
        POLY[(y, str(f['properties']['kerulet']).strip().upper())] = shape(f['geometry']).buffer(0.003)   # ~250 m tűrés
EVP = {'1930_elott': [1906, 1917, 1929], '1930_1949': [1929, 1936, 1948, 1949], '1950': [1950]}
H = pd.read_csv('idogep_talalatok.txt', sep='|', header=None, names=['q', 'egyezes', 'idogep_nev', 'idogep_evek', 'lon', 'lat'], dtype=str)
H['lon'] = pd.to_numeric(H.lon, errors='coerce'); H['lat'] = pd.to_numeric(H.lat, errors='coerce')
K = pd.read_csv('N018_kerdes_csoportok.csv').merge(H, on='q', how='left')
def dont(r):
    if pd.isna(r.egyezes): return 'nincs_talalat'
    if pd.isna(r.lon): return 'nev_van_pont_nincs'
    ker = str(r['Kerület']).strip().upper() if pd.notna(r['Kerület']) else ''
    if not ker: return 'kerulet_nelkul'
    p = Point(r.lon, r.lat); polys = [POLY[(y, ker)] for y in EVP[r['Korszak']] if (y, ker) in POLY]
    if not polys: return 'kerulet_ismeretlen'
    return 'kerulet_egyezik' if any(pl.contains(p) for pl in polys) else 'mas_kerulet'
K['idogep_ellenorzes'] = K.apply(dont, axis=1)
print(K.groupby('idogep_ellenorzes').agg(csoport=('q', 'size'), tetel=('Tétel', 'sum')))
print(K.groupby(['idogep_ellenorzes', 'egyezes']).size())
print(K[K.idogep_ellenorzes == 'mas_kerulet'][['Kerület', 'Korszak', 'Leggyakoribb alak', 'idogep_nev', 'Tétel']].sort_values('Tétel', ascending=False).head(25).to_string(index=False))
K.to_csv('N018_idogep_ellenorzes.csv', index=False, encoding='utf-8-sig')
