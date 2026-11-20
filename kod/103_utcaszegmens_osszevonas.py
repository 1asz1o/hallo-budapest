# 103 – azonos (vagy OCR-változatú) nevű, egymáshoz csatlakozó utcaszegmensek összevonása az 1929-es utcarétegben
# Ha két utcageometria neve azonos (vagy a 102 szerinti hasonló alak, azonos utcatípussal) és a vonalak ≤ 30 m-re vannak egymástól
# (egy vonalba esnek / csatlakoznak, jellemzően a kerülethatáron kettévágott utcák), egyetlen utcává vonjuk össze.
# A távoli névrokonok (pl. budai és pesti Sas utca) külön maradnak. A tételek utca_id-je az összevont utcára mutat.
import json, collections, re, unicodedata, sys
from shapely.geometry import shape, mapping
from shapely.ops import unary_union, linemerge
from pyproj import Transformer
from shapely.ops import transform
import warnings; warnings.filterwarnings('ignore')
from rapidfuzz import fuzz
D = '/home/claude/work/site/data/'
U = json.load(open(D + 'utcak_1929.json')); E = json.load(open(D + 'elofizetok_1929.json'))
TR = Transformer.from_crs(4326, 23700, always_xy=True).transform
def fold(s): return unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
TIP = re.compile(r'[-\s](u|utca|út|krt|körút|tér|rkp|rakpart|köz|sor|sétány|fasor|lejtő|lépcső)\.?$', re.I)
_TN = {'u': 'utca', 'krt': 'korut', 'rkp': 'rakpart'}
def tipus(u): m = TIP.search(u or ''); x = fold(m.group(1)) if m else ''; return _TN.get(x, x)
def nevresz(u): return fold(TIP.sub('', u or '')).replace('cz', 'c').replace('-', ' ').strip()
from rapidfuzz.distance import Levenshtein
def kozel(x, y):   # OCR-tűrés: rövid neveknél egy, hosszabbaknál két karakter eltérés (pl. Kiráty → Király, Bzív → Szív)
    d = Levenshtein.distance(x, y); L = min(len(x), len(y))
    return d <= (2 if L >= 9 else 1 if L >= 4 else 0)
def hasonlo(a, b): return a == b or (tipus(a) == tipus(b) and (fuzz.ratio(nevresz(a), nevresz(b)) >= 88 or kozel(nevresz(a), nevresz(b))))
F = U['features']
# 0) megtartott nevű utcák: ha a szegmens neve lényegében a mai név (a vonal a mai utcával esik egybe), a helyes alak az azonos mai utcájú
#    szegmensek közös neve: a mai névvel betűre egyező alak, ha számottevő (≥ 20% a tételek szerint), különben a legtöbb tételes alak
MAITIP = re.compile(r'\s(utca|út|körút|tér|rakpart|köz|sor|sétány|fasor|lejtő|lépcső|dűlő|udvar|telep|liget|park|híd|kert|árok)$')
def mai_alap(m): return fold(MAITIP.sub('', m or '')).replace('cz', 'c').replace('-', ' ').strip()
def megtartott(u, m):
    a, b = nevresz(u), mai_alap(m)
    if not a or not b: return False
    a2, b2 = fold(TIP.sub('', u or '')).replace('-', ' ').strip(), fold(MAITIP.sub('', m or '')).replace('-', ' ').strip()
    L = min(len(a), len(b)); d = min(Levenshtein.distance(a, b), Levenshtein.distance(a2, b2))
    return d <= max(2, L // 3) or max(fuzz.ratio(a, b), fuzz.ratio(a2, b2)) >= 72
csm = collections.defaultdict(list)
for f in F:
    m = f['properties'].get('mai')
    if m and megtartott(f['properties']['nev'], m): csm[(m, tipus(f['properties']['nev']))].append(f)
atnev = 0
for (m, tp), fs in csm.items():
    n = collections.Counter()
    for f in fs: n[f['properties']['nev']] += f['properties']['n']
    mx = max(n.values()); egy = [v for v in n if TIP.sub('', v).replace('-', ' ').strip() == MAITIP.sub('', m) and n[v] >= 1]   # ha a mai névvel betűre egyező alak egyáltalán előfordul, az a helyes
    jo = max(egy, key=lambda v: n[v]) if egy else max(n, key=lambda v: n[v])
    if not egy and nevresz(jo) != mai_alap(m) and Levenshtein.distance(nevresz(jo), mai_alap(m)) <= 2:
        # betűhiba (nem csak korabeli helyesírás / ékezet): a vonal a mai utcával esik egybe → a mai név alakja + a kötet típusjele (pl. Petőti-u → Petőfi-u)
        tj = TIP.search(jo); jo = MAITIP.sub('', m) + (tj.group(0) if tj else '')
    for f in fs:
        if f['properties']['nev'] != jo:
            f['properties'].setdefault('regi', []).append(f['properties']['nev']); f['properties']['nev'] = jo; atnev += 1
print('1929: mai névvel egyeztetett szegmensnév-javítás:', atnev)
G = [transform(TR, shape(f['geometry'])) for f in F]
par = list(range(len(F)))
def find(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
by = collections.defaultdict(list)
for i, f in enumerate(F): by[(tipus(f['properties']['nev']), nevresz(f['properties']['nev'])[:3])].append(i)
par_db = 0
for grp in by.values():
    for a in range(len(grp)):
        for b in range(a + 1, len(grp)):
            i, j = grp[a], grp[b]
            if hasonlo(F[i]['properties']['nev'], F[j]['properties']['nev']) and G[i].distance(G[j]) <= 30 and find(i) != find(j):
                par[find(j)] = find(i); par_db += 1
csop = collections.defaultdict(list)
for i in range(len(F)): csop[find(i)].append(i)
ROM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']
uj = []; remap = {}; jelentes = []
for r, ix in csop.items():
    ix.sort(key=lambda i: -F[i]['properties']['n'])
    def mai_egyezik(i):   # az a változat, amelyik betűre (ékezetre) is egyezik a mai névvel, megelőzi a gyakoribb OCR-alakot
        p = F[i]['properties']; a = TIP.sub('', p['nev']).replace('-', ' ').strip(); b = re.sub(r'\s(utca|út|körút|tér|rakpart|köz|sor|sétány|fasor|lejtő|lépcső)$', '', p.get('mai') or '')
        return a == b
    ix.sort(key=lambda i: (not mai_egyezik(i), -F[i]['properties']['n']))
    fo = F[ix[0]]['properties']
    kers = sorted({F[i]['properties']['ker'] for i in ix if F[i]['properties'].get('ker')}, key=lambda k: ROM.index(k) if k in ROM else 99)
    geo = unary_union([shape(F[i]['geometry']) for i in ix])
    try: geo = linemerge(geo)
    except Exception: pass
    p = dict(fo); p['id'] = fo['id'];   # a fő szegmens azonosítója marad (a rétegben nem szereplő utca_id-k ne ütközzenek)
    p['ker'] = '–'.join(kers) if len(kers) > 1 else (kers[0] if kers else fo.get('ker'))
    p['n'] = sum(F[i]['properties']['n'] for i in ix)
    p.pop('regi', None)
    if len(ix) == 1 and F[ix[0]]['properties'].get('regi'): p['valtozatok'] = F[ix[0]]['properties']['regi']
    if len(ix) > 1:
        p['valtozatok'] = sorted(({F[i]['properties']['nev'] for i in ix} | {r for i in ix for r in F[i]['properties'].get('regi', [])}) - {fo['nev']})
        jelentes.append(dict(nev=fo['nev'], szegmens=len(ix), kerulet=p['ker'], valtozatok=p['valtozatok']))
    for i in ix: remap[F[i]['properties']['id']] = p['id']
    uj.append({'type': 'Feature', 'properties': p, 'geometry': mapping(geo)})
U['features'] = uj
json.dump(U, open(D + 'utcak_1929.json', 'w'), ensure_ascii=False, separators=(',', ':'))
VAR = {f['properties']['id']: (f['properties']['nev'], f['properties'].get('valtozatok', [])) for f in uj}
cimjav = 0
for t in E['tetelek']:
    if t[10] is not None and t[10] >= 0:
        t[10] = remap.get(t[10], t[10]); nev, vv = VAR.get(t[10], ('', []))
        for v in sorted(vv, key=len, reverse=True):   # a címben szereplő OCR-változat cseréje az összevont utca nevére
            if v == nev or len(v) < 5: continue
            u, k = re.subn(r'(?<![\wÁÉÍÓÖŐÚÜŰáéíóöőúüű])' + re.escape(v) + r'(?![\wÁÉÍÓÖŐÚÜŰáéíóöőúüű])', lambda _m: nev, t[4] or '', count=1)   # csak egész szóként (különben pl. nyay-u → LóLónyay-u)
            if k: t[4] = u; cimjav += 1; break
print('1929: javított cím', cimjav)
json.dump(E, open(D + 'elofizetok_1929.json', 'w'), ensure_ascii=False, separators=(',', ':'))
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/102'
json.dump(dict(eredeti=len(F), osszevont=len(uj), osszevonas=len(jelentes), nevvaltozattal=sum(1 for j in jelentes if j['valtozatok']), lista=jelentes), open(out + '/103_utcaszegmensek.json', 'w'), ensure_ascii=False, indent=1)
print(len(F), '→', len(uj), 'utca;', len(jelentes), 'összevonás, ebből névváltozattal:', sum(1 for j in jelentes if j['valtozatok']))
print([ (j['nev'], j['kerulet'], j['valtozatok']) for j in jelentes if j['valtozatok']][:30])
