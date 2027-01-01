# H008 – az 1926-os utcánkénti réteg (haz26_utca.json): a H008_1926.py 177c-része utcakulccsal; utca-hozzárendelés és utómunka a 207a szerint.
import json, re, unicodedata, sys
from pyproj import Transformer
from shapely.geometry import shape, Point
from shapely.ops import transform as stransform
from shapely.strtree import STRtree
C26, C31, C33, C42, UTCAK, OUTF = sys.argv[1:7]
F_ = Transformer.from_crs(4326, 23700, always_xy=True).transform
fold_ = lambda s: re.sub(r'[^a-z]', '', unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode())
U = json.load(open(UTCAK))['features']
GE = [stransform(F_, shape(f['geometry'])) for f in U]; TREE = STRtree(GE)
NEVEK = [{fold_(n)[:6] for n in [f['properties']['nev'], f['properties'].get('mai')] + (f['properties'].get('valtozatok') or []) if fold_(n)} for f in U]
_c = {}
def SIDR(r):
    lon, lat = r.get('lon'), r.get('lat')
    if lon in (None, '') or lat in (None, ''): return -1
    k = (round(float(lon), 6), round(float(lat), 6), r.get('utca'), r.get('mai_utca'))
    if k in _c: return _c[k]
    p = Point(*F_(float(lon), float(lat)))
    jel = [int(i) for i in TREE.query(p.buffer(60))]
    nv = {fold_(r.get('utca'))[:6], fold_(r.get('mai_utca'))[:6]} - {''}
    d = sorted((GE[i].distance(p), i) for i in jel)
    s = next((i for dd, i in d if nv & NEVEK[i]), None)
    if s is None: s = int(d[0][1]) if d and d[0][0] <= 25 else -1
    _c[k] = s; return s
src = open('/home/claude/h008/H008_1926.py', encoding='utf-8').read()
src = src.replace("C26, C31, C33, C42, OUT, MODE = sys.argv[1:7]", "OUT, MODE = '/tmp/h008u_', 'repro'")
for a, b in [("for mm in [50, 100, 200, 500]:", "for mm in [1]:"), ("x, y = F(e['lon'], e['lat']); C[(int(x // mm), int(y // mm))].append(e)", "C[(SIDR(e), 0)].append(e)"),
             ("if nn < 5: continue", "if nn < 5 or kk[0] < 0: continue"),
             ("        x0, y0 = kk[0] * mm, kk[1] * mm; cs = [Bk(x0, y0), Bk(x0 + mm, y0), Bk(x0 + mm, y0 + mm), Bk(x0, y0 + mm)]\n        cs = [[round(a, 6), round(c2, 6)] for a, c2 in cs]\n", ""),
             ("'geometry': {'type': 'Polygon', 'coordinates': [cs + [cs[0]]]}})", "'geometry': dict(U[kk[0]]['geometry'], _sid=kk[0])})"),
             ("open(OUT + f'haz26_{mm}.json', 'w')", "open(OUTF, 'w')")]:
    assert src.count(a) == 1, a; src = src.replace(a, b)
g = dict(SIDR=SIDR, U=U, C26=C26, C31=C31, C33=C33, C42=C42, OUTF=OUTF, __name__='__h008u__')
exec(compile(src, 'H008_1926.py', 'exec'), g)
d = json.load(open(OUTF))
for f in d['features']:
    sid = f['geometry'].pop('_sid'); P = U[sid]['properties']; p = f['properties']
    p.update(sid=sid, nev=P['nev'], ker=P.get('ker'), mai=P.get('mai')); p['m'] = 'utca'
d['meret'] = 'utca'; d['egyseg'] = 'utca (1929-es utcahálózat)'
json.dump(d, open(OUTF, 'w'), ensure_ascii=False, separators=(',', ':')); print('utca', len(d['features']))
