# 100 – egységes rács (EOV, EPSG:23700, kezdőpont 0/0) választható cellamérettel: 50, 100, 200, 500 m
# Kimenet (honlap): data/racs/ipar_<m>.json (1929 szaknévsor, övezettípus), data/racs/haz_<m>.json (1933 ingatlan-címtár mutatói)
# Az övezettípusok a 038-as 500 m-es Ward-klaszterezés típusai; minden méretnél a legközelebbi típusközépponthoz (Hellinger-tér) sorolunk.
import csv, json, math, collections, os, sys
import numpy as np
from pyproj import Transformer
from scipy.spatial import cKDTree
SITE = '/home/claude/work/site/data/'; OUT = SITE + 'racs/'; os.makedirs(OUT, exist_ok=True)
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
SZ = [r for r in csv.DictReader(open('/mnt/user-data/outputs/AI_BP_TELEFON/07_szaknevsor/037_BPTEL_1929_szaknevsor_tetelek.csv', encoding='utf-8-sig'), delimiter=';') if r['geo_lat'] and r['agazat'] != 'Besorolatlan']
OLD = json.load(open(SITE + 'cellatipusok_500m.json'))['features']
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

# ---------- B) háztulajdon 1933 ----------
TIP = {'maganszemely': 'magan', 'hazaspar': 'magan', 'tulajdonostarsak': 'magan', 'hagyatek': 'magan', 'ceg': 'ceg', 'fovaros': 'kozt', 'allam': 'kozt', 'egyhazi': 'kozt', 'egyesulet': 'kozt'}
VILLA = {'villa', 'családi villa', 'bérvilla', 'családi ház'}
H = []
for r in csv.DictReader(open('/mnt/user-data/outputs/AI_BP_TELEFON/12_ingatlan_cimtar/048_haztulajdonosok_1933.csv', encoding='utf-8-sig'), delimiter=';'):
    if r['tetel_tipus'] != 'ingatlan' or not r['lat'] or r['geo_pontossag'] not in ('hazszam', 'hazszam_kozeli'): continue
    H.append(r)
def fl(x):
    try: return float(x)
    except (TypeError, ValueError): return None
# bérszint-tördeltség segédadatai (083 szerint): bérsűrűség, városi ötödök, 3 legközelebbi szomszéd ≤ 80 m
RV = []
for i, r in enumerate(H):
    ber = (fl(r['amb_pengo']) or 0) + (fl(r['akb_pengo']) or 0); t = fl(r['terulet_m2']); em = fl(r['emelet']) or 0
    if r['geo_pontossag'] == 'hazszam' and ber > 0 and t and t >= 50: RV.append((i, math.log(ber / (t * (em + 1)))))
X = np.array([F(float(H[i]['lon']), float(H[i]['lat'])) for i, _ in RV]); V = np.array([v for _, v in RV])
Q = np.quantile(V, [.2, .4, .6, .8]); kv = np.searchsorted(Q, V)
T = cKDTree(X); dd, nb = T.query(X, k=4)
kontr = np.array([np.mean([abs(V[i] - V[j]) for j, d in zip(nb[i][1:], dd[i][1:]) if d < 80] or [np.nan]) for i in range(len(V))])
RVIX = {i: j for j, (i, _) in enumerate(RV)}
def gini(x):
    x = np.sort(np.exp(x)); n = len(x); return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum()))
def lakik(r):   # helyben lakó tulajdonos: a lakcím utcaneve és házszáma egyezik az ingatlanéval
    l = (r['tulajdonos_lakcim'] or '').lower()
    if not l: return None
    u = (r['utca'] or '').lower().split('-')[0][:6]; h = (r['hazszam'] or '').split('/')[0]
    return bool(u and u in l and h and h in l) or l.strip(' .') in ('u. o.', 'uo', 'u.o.', 'ugyanott', 'helyben')
for m in MERETEK:
    C = collections.defaultdict(list)
    for i, r in enumerate(H): C[kulcs(float(r['lon']), float(r['lat']), m)].append(i)
    feat = []
    for k, ix in C.items():
        if len(ix) < 5: continue
        R = [H[i] for i in ix]; n = len(R)
        tp = collections.Counter(TIP.get(r['tulajdonos_tipus'], 'egyeb') for r in R)
        bers = [b for b in ((fl(r['amb_pengo']) or 0) + (fl(r['akb_pengo']) or 0) for r in R) if b > 0]
        ems = [fl(r['emelet']) for r in R if fl(r['emelet']) is not None]
        mag = [r for r in R if TIP.get(r['tulajdonos_tipus']) == 'magan' and r['rendeltetes'] != 'telek']
        ul = [lakik(r) for r in mag]; ul = [x for x in ul if x is not None]
        nok = [r['no'] for r in R if TIP.get(r['tulajdonos_tipus']) == 'magan' and r['no'] in ('0', '1')]
        p = dict(n=n, ber=round(float(np.median(bers)), 0) if bers else None,
                 ceg=round(100 * tp['ceg'] / n, 1), kozt=round(100 * tp['kozt'] / n, 1), magan=round(100 * tp['magan'] / n, 1),
                 tars=round(100 * sum(r['tulajdonos_tipus'] == 'tulajdonostarsak' for r in R) / n, 1),
                 uo=round(100 * sum(ul) / len(ul), 1) if len(ul) >= 5 else None,
                 em=round(float(np.mean(ems)), 2) if ems else None,
                 telek=round(100 * sum(r['rendeltetes'] == 'telek' for r in R) / n, 1),
                 villa=round(100 * sum(r['rendeltetes'] in VILLA for r in R) / n, 1),
                 no=round(100 * sum(x == '1' for x in nok) / len(nok), 1) if len(nok) >= 5 else None, id=len(feat), m=m)
        jj = [RVIX[i] for i in ix if i in RVIX]
        if len(jj) >= 15:
            v = V[jj]; c = np.bincount(kv[jj], minlength=5) / len(jj); Hn = -sum(x * math.log(x) for x in c if x > 0) / math.log(5)
            kk = kontr[jj]; kk = kk[~np.isnan(kk)]; sd = v.std()
            p.update(fr_n=len(jj), fr_gini=round(gini(v), 3), fr_kev=round(float(Hn), 3),
                     fr_kontr=round(float(kk.mean()), 3) if len(kk) >= 10 else None,
                     fr_tord=round(float(kk.mean() / (sd * 2 / math.sqrt(math.pi))), 3) if len(kk) >= 10 and sd > 0 else None)
        feat.append({'type': 'Feature', 'id': p['id'], 'properties': p, 'geometry': {'type': 'Polygon', 'coordinates': poli(k, m)}})
    json.dump({'type': 'FeatureCollection', 'meret': m, 'features': feat}, open(OUT + f'haz_{m}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    stat[f'haz_{m}'] = dict(cella=len(feat), tordeltseg_cella=sum('fr_gini' in f['properties'] for f in feat))
json.dump(stat, open(OUT + '../racs_stat.json', 'w'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(stat, ensure_ascii=False, default=str))
