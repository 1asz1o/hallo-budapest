# H006 – az 1931-es utcánkénti réteg (haz31_utca.json) újraszámolása a 174-es CSV-ből.
# Az utca-hozzárendelés (SIDR) a 207a_haz_utca.py szó szerinti átvétele; a mutatók a 174d / H004d logikája, cellakulcs helyett utcakulccsal.
import json, re, unicodedata, collections, csv, sys
from pyproj import Transformer
from shapely.geometry import shape, Point
from shapely.ops import transform as stransform
from shapely.strtree import STRtree
SRC, UTCAK, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
F = Transformer.from_crs(4326, 23700, always_xy=True).transform
fold = lambda s: re.sub(r'[^a-z]', '', unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode())
U = json.load(open(UTCAK))['features']
GE = [stransform(F, shape(f['geometry'])) for f in U]
TREE = STRtree(GE)
NEVEK = [{fold(n)[:6] for n in [f['properties']['nev'], f['properties'].get('mai')] + (f['properties'].get('valtozatok') or []) if fold(n)} for f in U]
_c = {}
def SIDR(r):
    lon, lat = r.get('lon'), r.get('lat')
    if lon in (None, '') or lat in (None, ''): return -1
    k = (round(float(lon), 6), round(float(lat), 6), r.get('utca'), r.get('mai_utca'))
    if k in _c: return _c[k]
    p = Point(*F(float(lon), float(lat)))
    jel = [int(i) for i in TREE.query(p.buffer(60))]
    nv = {fold(r.get('utca'))[:6], fold(r.get('mai_utca'))[:6]} - {''}
    d = sorted((GE[i].distance(p), i) for i in jel)
    s = next((i for dd, i in d if nv & NEVEK[i]), None)
    if s is None: s = int(d[0][1]) if d and d[0][0] <= 25 else -1
    _c[k] = s; return s
B = lambda v: v == 'True'
T = [r for r in csv.DictReader(open(SRC, encoding='utf-8-sig'), delimiter=';') if r['tetel_tipus'] == 'ingatlan' and r['lat'] and not B(r['nev_gyanus']) and r['tulajdonos_nev']]
TARS = re.compile(r'(és\s+(b\.\s*)?t(ár)?s|társai|tsai|testvér|örökös|birtoktárs|és neje|és férje|gyermekei)', re.I)
C = collections.defaultdict(list)
for e in T: C[(SIDR(e), 0)].append(e)
feat = []
for k, R in C.items():
    n = len(R)
    if n < 5 or k[0] < 0: continue
    p = dict(n=n, ceg=round(100 * sum(e['tulajdonos_tipus'] == 'ceg' for e in R) / n, 1), kozt=round(100 * sum(e['tulajdonos_tipus'] == 'kozt' for e in R) / n, 1),
             tars=round(100 * sum(bool(TARS.search(e['tulajdonos_nev'])) for e in R) / n, 1), m=1)
    V = [e for e in R if B(e['kapcs_biztos']) and e['valt_31_33'] in ('True', 'False')]
    if len(V) >= 5: p['v31'] = round(100 * sum(B(e['valt_31_33']) for e in V) / len(V), 1); p['v31n'] = len(V)
    feat.append({'type': 'Feature', 'id': len(feat), 'properties': dict(p, id=len(feat)), 'geometry': U[k[0]]['geometry'], '_sid': k[0]})
for f in feat:
    sid = f.pop('_sid'); P = U[sid]['properties']; p = f['properties']
    p.update(sid=sid, nev=P['nev'], ker=P.get('ker'), mai=P.get('mai')); p['m'] = 'utca'
d = {'type': 'FeatureCollection', 'meret': 'utca', 'features': feat, 'egyseg': 'utca (1929-es utcahálózat)'}
json.dump(d, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
print(dict(utca=len(feat), hazak=sum(f['properties']['n'] for f in feat), v31=sum('v31' in f['properties'] for f in feat)))
