# H007 – az 1942-es utcánkénti réteg (haz42_utca.json) újraszámolása: a H007_172c_173c.py mutatói utcakulccsal,
# az utca-hozzárendelés (SIDR) és az utómunka (utcanév, kerület, i38) a 207a_haz_utca.py szó szerinti átvétele.
import json, re, unicodedata, collections, sys
from pyproj import Transformer
from shapely.geometry import shape, Point
from shapely.ops import transform as stransform
from shapely.strtree import STRtree
C33, C42, C38, UTCAK, OUTF = sys.argv[1:6]
F = Transformer.from_crs(4326, 23700, always_xy=True).transform
fold = lambda s: re.sub(r'[^a-z]', '', unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode())
U = json.load(open(UTCAK))['features']
GE = [stransform(F, shape(f['geometry'])) for f in U]; TREE = STRtree(GE)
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
def G(k): g = dict(U[k[0]]['geometry']); g['_sid'] = k[0]; return g
src = open('/home/claude/h007/H007_172c_173c.py', encoding='utf-8').read().split('# ---- 173c')[0]
src = src.replace("C33, C42, C38, OUT, STAT = sys.argv[1:6]", "")
for a, b in [('for m in [50, 100, 200, 500]:', 'for m in [1]:'), ("C[kulcs(r['lon'], r['lat'], m)].append(r)", "C[(SIDR(r), 0)].append(r)"),
             ("'geometry': {'type': 'Polygon', 'coordinates': poli(k, m)}", "'geometry': G(k)"), ('if n < 5: continue', 'if n < 5 or k[0] < 0: continue'),
             ("json.dump(ossz, open(STAT + '172c_stat.json', 'w'), ensure_ascii=False, indent=1)", "")]:
    assert src.count(a) == 1, a; src = src.replace(a, b)
g = {'SIDR': SIDR, 'G': G, 'C33': C33, 'C42': C42, '__name__': '__h007__'}
exec(compile(src, 'H007_172c_173c.py', 'exec'), g)
d = g['GR'][1]
I38 = collections.defaultdict(list)
for o in g['rd'](C38):
    if o['valt'] and o['idozites'] in ('1938_elott', '1938_utan') and o.get('lat'): I38[SIDR(o)].append(o)
for f in d['features']:
    sid = f['geometry'].pop('_sid'); P = U[sid]['properties']; p = f['properties']
    p.update(sid=sid, nev=P['nev'], ker=P.get('ker'), mai=P.get('mai')); p['m'] = 'utca'
    L = I38.get(sid, [])
    if len(L) >= 5: p['i38'] = round(100 * sum(o['idozites'] == '1938_utan' for o in L) / len(L), 1); p['i38n'] = len(L)
d['meret'] = 'utca'; d['egyseg'] = 'utca (1929-es utcahálózat)'
json.dump(d, open(OUTF, 'w'), ensure_ascii=False, separators=(',', ':'))
print(dict(utca=len(d['features']), hazak=sum(f['properties']['n'] for f in d['features'])))
