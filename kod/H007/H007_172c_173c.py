# H007 – a 172c (1942-es rácsok és 1933→1942 váltási statisztika) és a 173c (1938-as időzítés a rácsokban) újraépítése CSV-bemenetből.
# A számítási logika a 172c_ingatlan1942_racs.py és a 173c_idozites_racs.py szó szerinti átvétele; csak a beolvasás más (CSV → a JSON-nal azonos típusok).
# Ha a 172-es CSV-ben van `kapcs_biztos` oszlop (H007), a változási mutatók csak a biztos (1:1) kapcsolatokon számolódnak.
import json, math, collections, re, unicodedata, statistics, sys, csv
from pyproj import Transformer
from rapidfuzz import fuzz
C33, C42, C38, OUT, STAT = sys.argv[1:6]   # 048 csv, 172 csv, 173b_idozites csv, kimeneti mappa (haz42_<m>.json), stat-előtag
F = Transformer.from_crs(4326, 23700, always_xy=True).transform; Bk = Transformer.from_crs(23700, 4326, always_xy=True).transform
def kulcs(lon, lat, m): x, y = F(lon, lat); return (int(x // m), int(y // m))
def poli(k, m):
    x0, y0 = k[0] * m, k[1] * m; cs = [Bk(x0, y0), Bk(x0 + m, y0), Bk(x0 + m, y0 + m), Bk(x0, y0 + m)]
    cs = [[round(a, 6), round(b, 6)] for a, b in cs]; return [cs + [cs[0]]]
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
TIP = {'maganszemely': 'magan', 'hazaspar': 'magan', 'tulajdonostarsak': 'magan', 'hagyatek': 'magan', 'ceg': 'ceg', 'fovaros': 'kozt', 'allam': 'kozt', 'egyhazi': 'kozt', 'egyesulet': 'kozt'}
SZAM = {'emelet', 'ak_pengo', 'am_pengo', 'akb_pengo', 'amb_pengo', 'adomentes_lejarat', 'adomentes_evek', 'lat', 'lon'}
def tip(v, k):
    if v == '': return None
    if v in ('True', 'False'): return v == 'True'
    if k in SZAM:
        f = float(v); return int(f) if f.is_integer() and k not in ('lat', 'lon') else f
    return v
def rd(f):
    s = open(f, encoding='utf-8-sig').read(4096); d = ';' if s.split('\n')[0].count(';') > s.split('\n')[0].count(',') else ','
    return [{k: tip(v, k) for k, v in r.items()} for r in csv.DictReader(open(f, encoding='utf-8-sig'), delimiter=d)]
A = {r['haz_id']: r for r in rd(C33)}
B0 = rd(C42); VAN_B = 'kapcs_biztos' in B0[0]
B = [r for r in B0 if r['tetel_tipus'] == 'ingatlan' and r.get('lat') and r.get('geo_pontossag') in ('hazszam', 'interpolalt', 'szomszed_hazszam', 'hazszam_kozeli')]
for r in B:
    if VAN_B and r.get('kapcs_biztos') is not True: r['_k'] = None
    else: r['_k'] = r.get('haz1933')

def nevtorzs(n):
    n = re.sub(r'^(?:(?:özv|dr|Dr|ifj|id|néhai|br|báró|gr|gróf|v|vitéz|kk|kisk|Bpest|Bp|Magy|M|kir|m)\.?\s+)+', '', (n or '').strip())
    n = re.split(r'\s+és\s+|,|\(', n)[0]
    return re.sub(r'[^a-z]', '', fold(n))[:10]
def tulajdonos_valt(a, r):
    ta, tr = TIP.get(a.get('tulajdonos_tipus'), 'magan'), TIP.get(r['tulajdonos_tipus'], 'magan')
    if ta == tr == 'kozt': return False
    x, y = nevtorzs(a.get('tulajdonos_nev')), nevtorzs(r['tulajdonos_nev'])
    if not x or not y: return False
    return max(fuzz.ratio(x, y), fuzz.ratio(x[:6], y[:6])) < 75
def ber(r, y):
    a = (r.get('akb_pengo') or 0) + (r.get('amb_pengo') or 0) if y == 1933 else (r.get('ak_pengo') or 0) + (r.get('am_pengo') or 0)
    return a or None
def uj_epites(r):
    if r.get('adomentes_lejarat') and r.get('adomentes_evek'):
        ev = r['adomentes_lejarat'] - r['adomentes_evek']; return ev >= 1933, ev
    return False, None
stat = collections.Counter()
for r in B:
    a = A.get(r['_k'])
    r['_tip'] = TIP.get(r['tulajdonos_tipus'], 'magan'); r['_uj'], r['_epev'] = uj_epites(r)
    if a:
        r['_valt'] = tulajdonos_valt(a, r); stat['kapcsolt'] += 1; stat['valt'] += r['_valt']
        r['_tipvalt'] = (TIP.get(a.get('tulajdonos_tipus'), 'magan'), r['_tip'])
        b0, b1 = ber(a, 1933), ber(r, 1942); r['_berarany'] = (b1 / b0) if b0 and b1 else None
        r['_emvalt'] = (r.get('emelet') or 0) - (a.get('emelet') or 0) if r.get('emelet') is not None and a.get('emelet') is not None else None
def med(x): x = [v for v in x if v is not None]; return round(statistics.median(x), 3) if x else None
GR = {}
for m in [50, 100, 200, 500]:
    C = collections.defaultdict(list)
    for r in B: C[kulcs(r['lon'], r['lat'], m)].append(r)
    feat = []
    for k, R in C.items():
        n = len(R)
        if n < 5: continue
        K = [r for r in R if r.get('_k') and r['_k'] in A]
        p = dict(n=n, k=len(K), ceg=round(100 * sum(r['_tip'] == 'ceg' for r in R) / n, 1), kozt=round(100 * sum(r['_tip'] == 'kozt' for r in R) / n, 1),
                 magan=round(100 * sum(r['_tip'] == 'magan' for r in R) / n, 1), uo=round(100 * sum(r['tulajdonos_lakcim'] == 'ugyanott' for r in R) / n, 1),
                 em=med([r.get('emelet') for r in R]), ber=med([ber(r, 1942) for r in R]), kf=round(100 * sum(bool(r['kozponti_futes']) for r in R) / n, 1),
                 lift=round(100 * sum(bool(r['lift']) for r in R) / n, 1), uj=round(100 * sum(r['_uj'] for r in R) / n, 1), m=m)
        if len(K) >= 5:
            p['valt'] = round(100 * sum(r['_valt'] for r in K) / len(K), 1)
            p['magan_ceg'] = round(100 * sum(r['_tipvalt'] == ('magan', 'ceg') for r in K) / len(K), 1)
            p['magan_kozt'] = round(100 * sum(r['_tipvalt'] == ('magan', 'kozt') for r in K) / len(K), 1)
            p['berv'] = med([r['_berarany'] for r in K]); p['emv'] = med([r['_emvalt'] for r in K])
        feat.append({'type': 'Feature', 'id': len(feat), 'properties': dict(p, id=len(feat)), 'geometry': {'type': 'Polygon', 'coordinates': poli(k, m)}})
    GR[m] = {'type': 'FeatureCollection', 'meret': m, 'features': feat}; stat[f'cella_{m}'] = len(feat)
I = B
L = [r for r in I if r.get('_k') and r['_k'] in A]
ossz = dict(hazak_terkepen=len(I), kapcsolt_1933=stat['kapcsolt'], tulajdonosvaltas_arany=round(stat['valt'] / stat['kapcsolt'], 3),
            tipus_1942=dict(collections.Counter(r['_tip'] for r in I)), uj_epites_1933_utan=sum(r['_uj'] for r in I),
            kozponti_futes=sum(bool(r['kozponti_futes']) for r in I), lift=sum(bool(r['lift']) for r in I),
            tipusvaltas=dict(collections.Counter(f'{a}→{b}' for r in I if r.get('_tipvalt') for a, b in [r['_tipvalt']] if a != b)),
            berarany_median=med([r.get('_berarany') for r in I]),
            valtas_keruletenkent={k: round(sum(r['_valt'] for r in L if r['kerulet'] == k) / max(1, sum(1 for r in L if r['kerulet'] == k)), 3) for k in ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']},
            cellak={k: v for k, v in stat.items() if k.startswith('cella')})
json.dump(ossz, open(STAT + '172c_stat.json', 'w'), ensure_ascii=False, indent=1)
# ---- 173c
O = rd(C38)
D = [o for o in O if o['valt'] and o['idozites'] in ('1938_elott', '1938_utan') and o.get('lat')]
st = {}
for m in [50, 100, 200, 500]:
    C = collections.defaultdict(list)
    for o in D:
        x, y = F(o['lon'], o['lat']); C[(int(x // m), int(y // m))].append(o)
    G = GR[m]; n = 0
    for f in G['features']:
        p = f['properties']; p.pop('i38', None); p.pop('i38n', None)
        cs = f['geometry']['coordinates'][0][:4]
        lo, la = sum(c[0] for c in cs) / 4, sum(c[1] for c in cs) / 4
        x, y = F(lo, la); Lc = C.get((int(x // m), int(y // m)), [])
        if len(Lc) >= 5:
            p['i38'] = round(100 * sum(o['idozites'] == '1938_utan' for o in Lc) / len(Lc), 1); p['i38n'] = len(Lc); n += 1
    json.dump(G, open(OUT + f'haz42_{m}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    st[f'cella_{m}'] = n
V = [o for o in O if o['valt']]
D = [o for o in V if o['idozites'] in ('1938_elott', '1938_utan')]
pct = lambda L: round(100 * sum(o['idozites'] == '1938_utan' for o in L) / max(1, len(L)), 1)
st.update(valtas=len(V), eldontheto=len(D), eldonthetetlen=collections.Counter(o['idozites'] for o in V if o not in D),
          utan_arany=pct(D),
          keruletenkent={k: [len(L), pct(L)] for k in ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X'] for L in [[o for o in D if o['kerulet'] == k]]},
          tipusvaltas={f'{a}→{b}': [len(L), pct(L)] for a, b in [('magan', 'magan'), ('magan', 'ceg'), ('ceg', 'magan'), ('magan', 'kozt'), ('kozt', 'magan'), ('ceg', 'ceg')]
                       for L in [[o for o in D if (o['tip33'], o['tip42']) == (a, b)]]})
nv = [o for o in O if not o['valt'] and o['talalt_a'] is not None]
st['erzekenyseg_valtozatlan'] = round(sum(bool(o['talalt_a']) for o in nv) / len(nv), 3)
json.dump(st, open(STAT + '173c_stat.json', 'w'), ensure_ascii=False, indent=1)
print('172c', ossz['kapcsolt_1933'], ossz['tulajdonosvaltas_arany'], '| 173c', st['valtas'], st['eldontheto'], st['utan_arany'])
