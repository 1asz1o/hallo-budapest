# 049 – geokódolatlan utcák pótlása Budapest Időgép-találatokkal (utcaszintű pont)
import json, math, collections, csv
import numpy as np
Q = json.load(open('idogep_q48.json')); qs = Q['queries']; pairs = Q['pairs']
hits = collections.defaultdict(list)
for t in open('idogep48_raw.txt').read().strip().split(';'):
    i, x, y = t.split(','); v = int(x)
    lon = (18 + v / 1e5) if v >= 90000 else (19 + v / 1e5); lat = 47 + int(y) / 1e5
    hits[qs[int(i)]].append((lat, lon))
R = json.load(open('ing1933_geo.json'))
byker = collections.defaultdict(list)
for r in R:
    if r.get('lat') and r['geo_pontossag'] != 'nincs': byker[r['kerulet']].append((r['lat'], r['lon']))
KD = {k: np.array(v) for k, v in byker.items()}
def dmin(k, p):
    a = KD[k]; dy = (a[:, 0] - p[0]) * 111320; dx = (a[:, 1] - p[1]) * 111320 * math.cos(math.radians(47.5))
    return float(np.sqrt(dx * dx + dy * dy).min())
sol = {}; stat = collections.Counter()
for p in pairs:
    cands = []
    for q in p['q']: cands += hits.get(q, [])
    if not cands: stat['nincs_talalat'] += 1; continue
    sc = sorted(((dmin(p['ker'], c), c) for c in cands))
    best = sc[0]
    if best[0] > 600: stat['tavoli_talalat'] += 1; continue
    near = [c for d, c in sc if d <= best[0] + 150 and math.dist(c, best[1]) < 0.006]
    lat = sum(c[0] for c in near) / len(near); lon = sum(c[1] for c in near) / len(near)
    sol[p['ker'] + '|' + p['utca']] = (round(lat, 6), round(lon, 6), round(best[0]))
    stat['potolva'] += 1; stat['potolva_ingatlan'] += p['n']
n = 0
for r in R:
    k = (r['kerulet'] or '') + '|' + (r['utca'] or '')
    if r['geo_pontossag'] == 'nincs' and k in sol:
        r['lat'], r['lon'] = sol[k][0], sol[k][1]; r['geo_pontossag'] = 'utca_idogep'; r['geo_modszer'] = 'idogep_049'; n += 1
json.dump(R, open('ing1933_geo.json', 'w'), ensure_ascii=False)
gs = collections.Counter(r['geo_pontossag'] for r in R if r['tetel_tipus'] == 'ingatlan')
print(dict(stat), n, dict(gs))
with open('/mnt/user-data/outputs/AI_BP_TELEFON/12_ingatlan_cimtar/049_idogep_potlas.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['kerulet', 'utca_ocr', 'ingatlan_db', 'lekerdezesek', 'lat', 'lon', 'tav_kerulet_pontfelhotol_m'])
    for p in pairs:
        s = sol.get(p['ker'] + '|' + p['utca']); w.writerow([p['ker'], p['utca'], p['n'], ' / '.join(p['q'])] + (list(s) if s else ['', '', '']))
json.dump(dict(stat=stat, rendszer=dict(gs)), open('049_idogep_stat.json', 'w'), ensure_ascii=False)
