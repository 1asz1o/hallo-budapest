"""B019 – data/bunos_keruleti.json bővítése: 1928–1944 és 1945–1949, 14 (1930–1949-es) kerület, 1000 lakosra.
Népesség: 1930 – KSH 1930. évi nsz. 2. rész, II/1. tábla; 1941, 1949 – B018 rekonstrukció (KSH 1960. évi nsz. 3.e, 4.6. tábla kerületrészeiből).
Kerület: a lakcímben megadott kerületszám (1930-tól), egyébként a pont helye a 14 kerületes poligonokon (keruletek_1945.json)."""
import csv, json, sys, collections
from shapely.geometry import shape, Point
SRC, KER14, OLD, NEP, OUT = sys.argv[1:6]
R = json.load(open(OLD)); n = json.load(open(NEP))
sys.path.insert(0, '/home/claude/b017'); from nsz1930_kerulet import R as R30
ROM = ['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV']
p30 = {k: v[0] for k, v in R30.items()}
DEN = {'1928–1944': {k: (p30[k] + n['nep1941'][k]) / 2 for k in ROM}, '1945–1949': {k: n['nep1949'][k] for k in ROM}}
poly = [(f['properties']['kerulet'], shape(f['geometry'])) for f in json.load(open(KER14))['features']]
cnt = {s: collections.Counter() for s in DEN}; mod = collections.Counter()
for r in csv.DictReader(open(SRC, encoding='utf-8-sig')):
    if r['bp'] != '1' or not r['ev'].isdigit() or not r['szerep'].startswith('vádlott'): continue
    e = int(r['ev']); s = '1928–1944' if 1928 <= e <= 1944 else '1945–1949' if 1945 <= e <= 1949 else None
    if not s: continue
    k = None
    try: kk = int(float(r['kerulet']))
    except ValueError: kk = None
    if kk and e >= 1930 and 1 <= kk <= 14: k = ROM[kk - 1]; mod['cimben'] += 1
    elif r['lat']:
        pt = Point(float(r['lon']), float(r['lat'])); k = next((q for q, g in poly if g.contains(pt)), None); mod['poligon'] += k is not None
    if k: cnt[s][k] += 1
for s, d in DEN.items():
    R['szeletek'][s] = dict(nep_ev='1930/1941' if s == '1928–1944' else '1949', k14=1,
                            ker={k: [cnt[s][k], round(d[k]), round(1000 * cnt[s][k] / d[k], 2)] for k in ROM})
R['forras14'] = '1930: KSH 1930. évi népszámlálás 2. rész; 1941, 1949: becslés a KSH 1960. évi népszámlálás 3.e kötet 4.6. táblájának kerületrészeiből'
json.dump(R, open(f'{OUT}/bunos_keruleti.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(mod); [print(s, sum(cnt[s].values()), sorted(((v[2], k) for k, v in R['szeletek'][s]['ker'].items()), reverse=True)) for s in DEN]
