# N033h – a 100_racs A) része (1929-es ipartopográfiai rács) a javított szaknévsori helyekkel
# 100 – egységes rács (EOV, EPSG:23700, kezdőpont 0/0) választható cellamérettel: 50, 100, 200, 500 m
# Kimenet (honlap): data/racs/ipar_<m>.json (1929 szaknévsor, övezettípus), data/racs/haz_<m>.json (1933 ingatlan-címtár mutatói)
# Az övezettípusok a 038-as 500 m-es Ward-klaszterezés típusai; minden méretnél a legközelebbi típusközépponthoz (Hellinger-tér) sorolunk.
import csv, json, math, collections, os, sys
import numpy as np
from pyproj import Transformer
from scipy.spatial import cKDTree
SITE = '/home/claude/N033/w/site/data/'; OUT = SITE + 'racs/'; os.makedirs(OUT, exist_ok=True)
MERETEK = [50, 100, 200, 500]
F = Transformer.from_crs(4326, 23700, always_xy=True).transform
B = Transformer.from_crs(23700, 4326, always_xy=True).transform
def kulcs(lon, lat, m):
    x, y = F(lon, lat); return (int(x // m), int(y // m))
def poli(k, m):
    x0, y0 = k[0] * m, k[1] * m
    cs = [B(x0, y0), B(x0 + m, y0), B(x0 + m, y0 + m), B(x0, y0 + m)]
    cs = [[round(a, 6), round(b, 6)] for a, b in cs]; return [cs + [cs[0]]]
def bb(p): xs = [c[0] for c in p[0]]; ys = [c[1] for c in p[0]]; return [min(xs), min(ys), max(xs), max(ys)]

# ---------- A) ipartopográfia 1929 ----------
SZ = [r for r in csv.DictReader(open('/home/claude/N033/N033_037_BPTEL_1929_szaknevsor_tetelek_v2.csv', encoding='utf-8-sig'), delimiter=';') if r['geo_lat'] and r['agazat'] != 'Besorolatlan']
OLD = json.load(open(SITE + 'cellatipusok_500m_eredeti.json'))['features']   # N033: rögzített típusközéppontok
SEC = sorted({s for f in OLD for s in f['properties']['profil']} | {r['agazat'] for r in SZ})
def hell(c):
    v = np.array([c.get(s, 0) for s in SEC], float); return np.sqrt(v / v.sum())
K = sorted({f['properties']['tipus'] for f in OLD})
CEN = np.array([np.mean([hell(f['properties']['profil']) for f in OLD if f['properties']['tipus'] == k], 0) for k in K])
chk = np.mean([K[int(np.argmin(((CEN - hell(f['properties']['profil'])) ** 2).sum(1)))] == f['properties']['tipus'] for f in OLD])
print('típusközéppont-próba az eredeti 500 m-es cellákon: %.0f%% egyezés' % (100 * chk))
stat = {'tipus_kozeppont_egyezes': round(float(chk), 3)}
for m in MERETEK:
    C = collections.defaultdict(collections.Counter)
    for r in SZ: C[kulcs(float(r['geo_lon']), float(r['geo_lat']), m)][r['agazat']] += 1
    MIN = 30 if m == 500 else 10                                   # 500 m: az eredeti küszöb; kisebb cellákban 10 tétel
    feat = []
    for k, c in C.items():
        n = sum(c.values())
        if n < MIN: continue
        t = K[int(np.argmin(((CEN - hell(c)) ** 2).sum(1)))]; p = poli(k, m)
        feat.append({'type': 'Feature', 'id': len(feat), 'properties': {'tipus': t, 'tetelek': n, 'profil': dict(c.most_common()), 'bb': bb(p), 'm': m}, 'geometry': {'type': 'Polygon', 'coordinates': p}})
    json.dump({'type': 'FeatureCollection', 'meret': m, 'min_tetel': MIN, 'features': feat}, open(OUT + f'ipar_{m}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    stat[f'ipar_{m}'] = dict(cella=len(feat), tipusok=collections.Counter(f['properties']['tipus'] for f in feat))


json.dump(stat, open('/home/claude/N033/N033h_ipar1929_stat.json', 'w'), ensure_ascii=False, indent=1, default=str); print({k: (v['cella'] if isinstance(v, dict) else v) for k, v in stat.items()})
