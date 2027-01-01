# 207a – ingatlan-mutatók utcánként (1926, 1931, 1933, 1942 + 1938-as időzítés)
# Minden térképezett házat az 1929-es utcahálózat (data/utcak_1929.json, 1041 utca) egy utcájához rendelünk:
#   a 60 m-en belüli utcák közül az, amelyiknek a neve (régi név, mai név vagy OCR-változat) egyezik a ház utcanevével;
#   ha nincs névegyezés, a 25 m-en belüli legközelebbi utca; különben a ház kimarad.
# A mutatókat a meglévő rácsszkriptek (100, 172c, 174d, 177c) változatlan logikájával számoljuk, csak a cellakulcs helyett utcakulccsal.
# Kimenet: site/data/racs/haz_utca.json, haz26_utca.json, haz31_utca.json, haz42_utca.json (+ i38), stat: an207/207a_stat.json
import json, re, unicodedata, collections
from pyproj import Transformer
from shapely.geometry import shape, Point
from shapely.ops import transform as stransform
from shapely.strtree import STRtree
W = '/home/claude/work/'; SITE = W + 'site/data/racs/'
F = Transformer.from_crs(4326, 23700, always_xy=True).transform
fold = lambda s: re.sub(r'[^a-z]', '', unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode())
U = json.load(open(W + 'site/data/utcak_1929.json'))['features']
GE = [stransform(F, shape(f['geometry'])) for f in U]
TREE = STRtree(GE)
NEVEK = [{fold(n)[:6] for n in [f['properties']['nev'], f['properties'].get('mai')] + (f['properties'].get('valtozatok') or []) if fold(n)} for f in U]
GEO = {i: f['geometry'] for i, f in enumerate(U)}
_c = {}; ST = collections.Counter()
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
    if s is not None: ST['nev'] += 1
    elif d and d[0][0] <= 25: s = int(d[0][1]); ST['kozeli'] += 1
    else: s = -1; ST['kimarad'] += 1
    _c[k] = s; return s
def G(k):
    g = dict(GEO[k[0]]); g['_sid'] = k[0]; return g

def futtat(fajl, csere, uj_kimenet, regi_kimenet):
    src = open(fajl).read()
    for a, b in csere:
        assert a in src, (fajl, a); src = src.replace(a, b)
    src = src.replace(regi_kimenet, uj_kimenet)
    g = {'SIDR': SIDR, 'G': G, '__name__': '__207__'}
    exec(compile(src, fajl, 'exec'), g)

LOOP = 'for m in [50, 100, 200, 500]:'
# 1933 (100_racs.py B része; az ipartopográfia-rész és a racs_stat írása kimarad)
s100 = open(W + 'code/100_racs.py').read()
s100 = s100.split('# ---------- A)')[0] + 'stat = {}\n' + s100.split('# ---------- B) háztulajdon 1933 ----------')[1]
s100 = s100.replace("json.dump(stat, open(OUT + '../racs_stat.json', 'w'), ensure_ascii=False, indent=1, default=str)", '')
open('/tmp/207_100b.py', 'w').write(s100)
futtat('/tmp/207_100b.py', [('for m in MERETEK:', 'for m in [1]:'), ("C[kulcs(float(r['lon']), float(r['lat']), m)].append(i)", "C[(SIDR(r), 0)].append(i)"),
                           ("'geometry': {'type': 'Polygon', 'coordinates': poli(k, m)}", "'geometry': G(k)"), ('if len(ix) < 5: continue', 'if len(ix) < 5 or k[0] < 0: continue')],
       "open(OUT + 'haz_utca.json', 'w')", "open(OUT + f'haz_{m}.json', 'w')")
# 1942 (172c)
futtat(W + 'ing/172c_ingatlan1942_racs.py', [(LOOP, 'for m in [1]:'), ("C[kulcs(r['lon'], r['lat'], m)].append(r)", "C[(SIDR(r), 0)].append(r)"),
       ("'geometry': {'type': 'Polygon', 'coordinates': poli(k, m)}", "'geometry': G(k)"), ('if n < 5: continue', 'if n < 5 or k[0] < 0: continue'),
       ("open('/home/claude/work/ing/172c_stat.json', 'w')", "open('/tmp/207_172c_stat.json', 'w')"), ('print(json.dumps(ossz', '(json.dumps(ossz')],
       "open(SITE + 'haz42_utca.json', 'w')", "open(SITE + f'haz42_{m}.json', 'w')")
# 1931 (174d)
futtat(W + 'ing31/174d_racs1931.py', [(LOOP, 'for m in [1]:'), ("x, y = F(e['lon'], e['lat']); C[(int(x // m), int(y // m))].append(e)", "C[(SIDR(e), 0)].append(e)"),
       ('if n < 5: continue', 'if n < 5 or k[0] < 0: continue'),
       ("        x0, y0 = k[0] * m, k[1] * m; cs = [Bk(x0, y0), Bk(x0 + m, y0), Bk(x0 + m, y0 + m), Bk(x0, y0 + m)]\n        cs = [[round(a, 6), round(b, 6)] for a, b in cs]\n", ''),
       ("'geometry': {'type': 'Polygon', 'coordinates': [cs + [cs[0]]]}", "'geometry': G(k)"),
       ("open('/home/claude/work/ing31/174d_stat.json', 'w')", "open('/tmp/207_174d_stat.json', 'w')"), ('; print(st)', '')],
       "open(SITE + 'haz31_utca.json', 'w')", "open(SITE + f'haz31_{m}.json', 'w')")
# 1926 (177c)
futtat(W + 'ing26/177c_racs1926.py', [(LOOP, 'for m in [1]:'), ("x, y = F(e['lon'], e['lat']); C[(int(x // m), int(y // m))].append(e)", "C[(SIDR(e), 0)].append(e)"),
       ('if n < 5: continue', 'if n < 5 or k[0] < 0: continue'),
       ("        x0, y0 = k[0] * m, k[1] * m; cs = [Bk(x0, y0), Bk(x0 + m, y0), Bk(x0 + m, y0 + m), Bk(x0, y0 + m)]\n        cs = [[round(a, 6), round(c, 6)] for a, c in cs]\n", ''),
       ("'geometry': {'type': 'Polygon', 'coordinates': [cs + [cs[0]]]}", "'geometry': G(k)"),
       ("open('/home/claude/work/ing26/177c_stat.json', 'w')", "open('/tmp/207_177c_stat.json', 'w')"), ('; print(st)', '')],
       "open(SITE + 'haz26_utca.json', 'w')", "open(SITE + f'haz26_{m}.json', 'w')")

# utómunka: utcanév, kerület a tulajdonságok közé; geometriából a segédkulcs ki; 1942-be az időzítés (173c logika)
I38 = collections.defaultdict(list)
for o in json.load(open(W + 'ing38/173b_idozites.json')):
    if o['valt'] and o['idozites'] in ('1938_elott', '1938_utan') and o.get('lat'): I38[SIDR(o)].append(o)
stat = {'hozzarendeles_hazak': dict(ST)}
for fn in ['haz_utca', 'haz26_utca', 'haz31_utca', 'haz42_utca']:
    d = json.load(open(SITE + fn + '.json'))
    for f in d['features']:
        sid = f['geometry'].pop('_sid'); P = U[sid]['properties']; p = f['properties']
        p.update(sid=sid, nev=P['nev'], ker=P.get('ker'), mai=P.get('mai')); p['m'] = 'utca'
        if fn == 'haz42_utca':
            L = I38.get(sid, [])
            if len(L) >= 5: p['i38'] = round(100 * sum(o['idozites'] == '1938_utan' for o in L) / len(L), 1); p['i38n'] = len(L)
    d['meret'] = 'utca'; d['egyseg'] = 'utca (1929-es utcahálózat)'
    json.dump(d, open(SITE + fn + '.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    stat[fn] = dict(utca=len(d['features']), hazak=sum(f['properties']['n'] for f in d['features']))
json.dump(stat, open(W + 'an207/207a_stat.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(stat, ensure_ascii=False, indent=1))
