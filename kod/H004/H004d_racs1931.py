# H004d – a honlap 1931-es rácsai (haz31_{50,100,200,500}.json) a javított tulajdonostípussal: a 174d eljárás a 174-es CSV-ből
# (a 174d a munkakörnyezet ing1931_kapcs.json fájlját olvasta; a CSV ugyanazokat a mezőket tartalmazza)
import csv, json, collections, re, sys
from pyproj import Transformer
src, out = sys.argv[1], sys.argv[2]
F = Transformer.from_crs(4326, 23700, always_xy=True).transform; Bk = Transformer.from_crs(23700, 4326, always_xy=True).transform
B = lambda v: v == 'True'
T = [r for r in csv.DictReader(open(src, encoding='utf-8-sig'), delimiter=';') if r['tetel_tipus'] == 'ingatlan' and r['lat'] and not B(r['nev_gyanus']) and r['tulajdonos_nev']]
TARS = re.compile(r'(és\s+(b\.\s*)?t(ár)?s|társai|tsai|testvér|örökös|birtoktárs|és neje|és férje|gyermekei)', re.I)
st = {}
for m in [50, 100, 200, 500]:
    C = collections.defaultdict(list)
    for e in T:
        x, y = F(float(e['lon']), float(e['lat'])); C[(int(x // m), int(y // m))].append(e)
    feat = []
    for k, R in C.items():
        n = len(R)
        if n < 5: continue
        p = dict(n=n, ceg=round(100 * sum(e['tulajdonos_tipus'] == 'ceg' for e in R) / n, 1), kozt=round(100 * sum(e['tulajdonos_tipus'] == 'kozt' for e in R) / n, 1),
                 tars=round(100 * sum(bool(TARS.search(e['tulajdonos_nev'])) for e in R) / n, 1), m=m)
        V = [e for e in R if B(e['kapcs_biztos']) and e['valt_31_33'] in ('True', 'False')]
        if len(V) >= 5: p['v31'] = round(100 * sum(B(e['valt_31_33']) for e in V) / len(V), 1); p['v31n'] = len(V)
        x0, y0 = k[0] * m, k[1] * m; cs = [Bk(x0, y0), Bk(x0 + m, y0), Bk(x0 + m, y0 + m), Bk(x0, y0 + m)]
        cs = [[round(a, 6), round(b, 6)] for a, b in cs]
        feat.append({'type': 'Feature', 'id': len(feat), 'properties': dict(p, id=len(feat)), 'geometry': {'type': 'Polygon', 'coordinates': [cs + [cs[0]]]}})
    json.dump({'type': 'FeatureCollection', 'meret': m, 'features': feat}, open(out + f'haz31_{m}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    st[f'cella_{m}'] = len(feat)
st['terkepezett'] = len(T); st['ceg_pct'] = round(100 * sum(e['tulajdonos_tipus'] == 'ceg' for e in T) / len(T), 1)
st['kozt_pct'] = round(100 * sum(e['tulajdonos_tipus'] == 'kozt' for e in T) / len(T), 1)
st['tars_pct'] = round(100 * sum(bool(TARS.search(e['tulajdonos_nev'])) for e in T) / len(T), 1)
json.dump(st, open(out + 'H004d_stat.json', 'w'), indent=1); print(st)
