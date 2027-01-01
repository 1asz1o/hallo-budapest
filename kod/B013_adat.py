"""B013 – kiegészítő adatok a Bűnös város fülhöz:
 data/bunos_kapcs.json   – vádlottankénti jelzők (telefon, háztulajdon, családi telefon, cégjegyző) a B011/B012 alapján
 data/bunos_keruleti.json – kerületi vádlottszám 1000 lakosra (1910-es és 1920-as népszámlálás, I–X. kerület)
Használat: python B013_adat.py <B003_ugy_szemely_geo.csv> <B011_parositasok.csv> <B012_elit_vadlottak.csv> <keruletek_1929_becsult.json> <kimenet>
"""
import csv, json, sys, collections
from shapely.geometry import shape, Point
SRC, P11, P12, KER, OUT = sys.argv[1:6]
# 1. jelzők
K = collections.defaultdict(dict)
for r in csv.DictReader(open(P11, encoding='utf-8-sig')):
    K[r['ugy_id']][r['nev']] = [int(r['telefon_ev'] or 0), int(r['haztulajdonos_ev'] or 0), int(r['haztartas_telefon']), '']
n12 = 0
for r in csv.DictReader(open(P12, encoding='utf-8-sig')):
    if r['bizonyossag'] != 'cim': continue        # csak a lakcímmel is igazolt egyezés kerül nyilvános felületre
    d = K[r['ugy_id']].setdefault(r['nev'], [0, 0, 0, ''])
    d[3] = r['kj_cegek'].split(' | ')[0] + f" ({r['kj_evek']})"; n12 += 1
json.dump(K, open(f'{OUT}/bunos_kapcs.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('jelzős ügy', len(K), 'cégjegyző', n12)
# 2. kerületi arányok – Budapest Székesfőváros Statisztikai Közleményei 52. (1921), „A kerületek népessége”
NEP = {1910: [71501, 41429, 49412, 25268, 63700, 156284, 181863, 151845, 88035, 51034],
       1920: [96606, 48878, 51317, 28419, 72275, 160882, 176407, 145296, 91398, 58769]}
ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']
poly = [(ROM.index(f['properties']['kerulet_1929']), shape(f['geometry'])) for f in json.load(open(KER))['features']]
SZ = [('1890–1918', 1890, 1918, 1910), ('1919–1920', 1919, 1920, 1920), ('1921–1927', 1921, 1927, 1920)]
cnt = {s[0]: collections.Counter() for s in SZ}; mod = collections.Counter()
for r in csv.DictReader(open(SRC, encoding='utf-8-sig')):
    if r['bp'] != '1' or not r['ev'].isdigit(): continue
    e = int(r['ev']); sz = next((s for s in SZ if s[1] <= e <= s[2]), None)
    if not sz: continue
    k = int(r['kerulet']) - 1 if r['kerulet'].isdigit() and 1 <= int(r['kerulet']) <= 10 else None
    if k is None and r['lat']:
        pt = Point(float(r['lon']), float(r['lat'])); k = next((i for i, g in poly if g.contains(pt)), None); mod['poligon'] += k is not None
    elif k is not None: mod['cimben'] += 1
    if k is not None: cnt[sz[0]][k] += 1
R = {'forras': 'Budapest Székesfőváros Statisztikai Közleményei 52. (1921): A kerületek népessége, 1910 és 1920',
     'szeletek': {s[0]: dict(nep_ev=s[3], ker={ROM[k]: [cnt[s[0]][k], NEP[s[3]][k], round(1000 * cnt[s[0]][k] / NEP[s[3]][k], 2)] for k in range(10)}) for s in SZ}}
json.dump(R, open(f'{OUT}/bunos_keruleti.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(mod); [print(s, {k: v[2] for k, v in R['szeletek'][s]['ker'].items()}) for s in R['szeletek']]
