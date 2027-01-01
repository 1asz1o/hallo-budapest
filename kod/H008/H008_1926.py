# H008 – az 1926→1933 kapcsolás (177b) 1:1 szűrése és a ráépülő 177b/177c újraszámolása CSV-bemenetből.
# A 177b/177c számítási logikája szó szerint átvéve (tulajdonosváltás-szabály a 173b-ből), csak a beolvasás CSV.
# Mód: --javit → az egy 1933-as házra mutató több biztos 1926-os tétel közül egy marad biztos:
#   a) azonos teljes házszám (alszámmal) az 1933-assal, Budán azonos hrsz-szel; ha több ilyen: az első;
#   b) ha nincs ilyen, de a csoport minden tétele ugyanaz a tulajdonos (kettős közlés): az első;
#   c) különben a csoport egyik tétele sem biztos.
#   A `haz1931` mindig az aktuális 174-es tábla egyetlen biztos (1:1) 1931-es tételéből.
import csv, json, re, sys, collections, statistics, unicodedata
from rapidfuzz import fuzz
from pyproj import Transformer
C26, C31, C33, C42, OUT, MODE = sys.argv[1:7]
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
CIM = r'(?:(?:özv|dr|ifj|id|idősb|ifjabb|néhai|néh|br|báró|gr|gróf|hg|herczeg|herceg|v|vitéz|kk|kisk|kiskorú|kiskorúak|tb|m\. kir)\.?\s+)+'
def torzs(n):
    n = re.sub(r'^' + CIM, '', (n or '').strip(), flags=re.I)
    n = re.sub(r'^[a-záéíóöőúüű]+i\s+(?=[A-ZÁÉÍÓÖŐÚÜŰ])', '', n)
    n = re.split(r'\s+és\s+|,|\(|\s+sz\.\s', n)[0]
    return re.sub(r'[^a-z]', '', fold(n))[:10]
TIP = {'maganszemely': 'magan', 'hazaspar': 'magan', 'tulajdonostarsak': 'magan', 'hagyatek': 'magan', 'ceg': 'ceg', 'fovaros': 'kozt', 'allam': 'kozt', 'egyhazi': 'kozt', 'egyesulet': 'kozt'}
def tv(a, r):
    ta, tr = TIP.get(a.get('tulajdonos_tipus'), 'magan'), TIP.get(r['tulajdonos_tipus'], 'magan')
    if ta == tr == 'kozt': return False
    x, y = torzs(a.get('tulajdonos_nev')), torzs(r['tulajdonos_nev'])
    if not x or not y: return False
    return max(fuzz.ratio(x, y), fuzz.ratio(x[:6], y[:6])) < 75
TIPX = {'magan': 'maganszemely', 'ceg': 'ceg', 'kozt': 'fovaros'}
def R(e): return {'tulajdonos_nev': e['tulajdonos_nev'], 'tulajdonos_tipus': TIPX.get(e.get('tulajdonos_tipus'), e.get('tulajdonos_tipus') or 'maganszemely')}
SZ = {'emelet', 'ak_aranykorona', 'akb_pengo', 'amb_pengo', 'ak_pengo', 'am_pengo', 'lat', 'lon'}
def tp(v, k):
    if v in ('', None): return None
    if v in ('True', 'False'): return v == 'True'
    if k in SZ:
        f = float(v); return int(f) if f.is_integer() and k not in ('lat', 'lon') else f
    return v
def rd(f):
    h = open(f, encoding='utf-8-sig').readline(); d = ';' if h.count(';') > h.count(',') else ','
    return [{k: tp(v, k) for k, v in r.items()} for r in csv.DictReader(open(f, encoding='utf-8-sig'), delimiter=d)], d
D0, d26 = rd(C26); cols26 = list(D0[0].keys())
A33 = {a['haz_id']: a for a in rd(C33)[0] if a['tetel_tipus'] == 'ingatlan'}
T31 = [e for e in rd(C31)[0] if e['tetel_tipus'] == 'ingatlan' and e.get('tulajdonos_nev') and not e.get('nev_gyanus')]
B42r = rd(C42)[0]; VB = 'kapcs_biztos' in B42r[0]
B42_by33 = {r['haz1933']: r for r in B42r if r['tetel_tipus'] == 'ingatlan' and r.get('haz1933') and (not VB or r.get('kapcs_biztos') is True)}
st = collections.Counter()
if MODE == 'javit':
    nh = lambda h: re.sub(r'[^0-9a-z/]', '', fold(h or ''))
    hr = lambda h: re.sub(r'[^\d/]', '', h or '')
    G = collections.defaultdict(list)
    for e in D0:
        if e['tetel_tipus'] == 'ingatlan' and e.get('biztos33') and e.get('haz1933'): G[e['haz1933']].append(e)
    for hid, L in G.items():
        if len(L) < 2: continue
        a = A33[hid]; ah = {hr(x) for x in re.split(r'[,;]|\s+és\s+', a.get('helyrajzi_szam') or '') if hr(x)}
        E = [e for e in L if nh(e['hazszam']) == nh(a['hazszam']) or (e['kerulet'] in ('I', 'II', 'III') and ah & {hr(x) for x in re.split(r'[,;|]', e.get('hrsz_mind') or e.get('helyrajzi_szam') or '') if hr(x)})]
        if E: keep, t = E[0], 'a'
        elif len({torzs(e['tulajdonos_nev']) for e in L}) == 1: keep, t = L[0], 'b'
        else: keep, t = None, 'c'
        st['csoport_' + t] += 1; st['csoport_tetel'] += len(L)
        for e in L:
            if e is not keep: e['biztos33'] = False; st['visszaminositve'] += 1
    by33 = {}
    for t in T31:
        if t.get('haz1933') and t.get('kapcs_biztos'): by33.setdefault(t['haz1933'], t)
    for e in D0:
        if e['tetel_tipus'] != 'ingatlan': continue
        t = by33.get(e['haz1933']) if e.get('biztos33') else None
        nv = t['haz_id'] if t else None
        if nv != e.get('haz1931'): st['haz1931_valtozott'] += 1
        e['haz1931'] = nv
    with open(OUT + '177_haztulajdonosok_1926.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols26, delimiter=d26); w.writeheader()
        for e in D0: w.writerow({k: ('' if v is None else v) for k, v in e.items()})
D26 = [e for e in D0 if e['tetel_tipus'] == 'ingatlan' and e.get('tulajdonos_nev')]
T31d = {t['haz_id']: t for t in T31}
par = [(e, A33[e['haz1933']] if e.get('biztos33') else None, T31d.get(e.get('haz1931')) if e.get('biztos33') else None) for e in D26]
n = len(D26)
S = dict(ingatlan_1926=n, kapcsolt_1933=sum(bool(e.get('haz1933')) for e in D26), kapcsolt_1933_biztos=sum(bool(e.get('biztos33')) for e in D26),
         kapcsolt_1931=sum(bool(t) for e, a, t in par), kapcsolt_1931_biztos=sum(bool(t) for e, a, t in par))
H3 = [(e, a, t) for e, a, t in par if a and t]
c = collections.Counter()
for e, a, t in H3:
    v26_31 = tv(R(e), R(t)); v31_33 = tv(R(t), a); v26_33 = tv(R(e), a)
    c[(v26_31, v31_33)] += 1; c['v26_33'] += v26_33
m = len(H3); S['proba_harmas_n'] = m
S['proba'] = {'1926=1931=1933': c[(False, False)], '1926=1931≠1933': c[(False, True)], '1926≠1931=1933': c[(True, False)], '1926≠1931≠1933': c[(True, True)],
              'valt_1926_1931_pct': round(100 * (c[(True, False)] + c[(True, True)]) / m, 1), 'valt_1931_1933_pct': round(100 * (c[(False, True)] + c[(True, True)]) / m, 1),
              'valt_1926_1933_pct': round(100 * c['v26_33'] / m, 1)}
P2 = [(e, a) for e, a, t in par if a]
S['valt_1926_1933'] = [len(P2), round(100 * sum(tv(R(e), a) for e, a in P2) / len(P2), 1)]
def ber33(a): return (a.get('akb_pengo') or 0) + (a.get('amb_pengo') or 0) or None
def ber42(r): return (r.get('ak_pengo') or 0) + (r.get('am_pengo') or 0) or None
BR = []
for e, a in P2:
    if e.get('ak_aranykorona') and ber33(a):
        r = B42_by33.get(a['haz_id'])
        BR.append(dict(haz1926=e['haz_id'], haz1933=a['haz_id'], kerulet=e['kerulet'], lat=e.get('lat'), lon=e.get('lon'),
                       ak1917=e['ak_aranykorona'], p1933=ber33(a), p1942=ber42(r) if r else None, em26=e.get('emelet'), em33=a.get('emelet')))
for b in BR: b['arany_33_17'] = b['p1933'] / b['ak1917']
S['ber_n'] = len(BR); S['ber_median_1933_per_1917'] = round(statistics.median(b['arany_33_17'] for b in BR), 3)
B3 = [b for b in BR if b['p1942']]; S['ber_n_1942'] = len(B3); S['ber_median_1942_per_1933'] = round(statistics.median(b['p1942'] / b['p1933'] for b in B3), 3)
BRs = sorted([b for b in BR if b['em26'] is not None and b['em26'] == b['em33']], key=lambda b: b['ak1917']); k = len(BRs) // 5
S['ber_otodok_1933_per_1917'] = [round(statistics.median(b['arany_33_17'] for b in BRs[i * k:(i + 1) * k]), 3) for i in range(5)]
S['kapcsolas_keruletenkent'] = {kk: round(sum(1 for e in D26 if e['kerulet'] == kk and e.get('biztos33')) / max(1, sum(1 for e in D26 if e['kerulet'] == kk)), 2) for kk in ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']}
S['ber_keruletenkent_1933_per_1917'] = {kk: round(statistics.median(b['arany_33_17'] for b in BR if b['kerulet'] == kk), 3) for kk in ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X'] if any(b['kerulet'] == kk for b in BR)}
json.dump(S, open(OUT + '177b_stat.json', 'w'), ensure_ascii=False, indent=1)
with open(OUT + '177b_berjovedelem_1917_1933_1942.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(BR[0].keys()), delimiter=';'); w.writeheader(); w.writerows(BR)
# ---- 177c
F = Transformer.from_crs(4326, 23700, always_xy=True).transform; Bk = Transformer.from_crs(23700, 4326, always_xy=True).transform
D = [e for e in D26 if e.get('biztos33') and e.get('lat')]
BRd = {b['haz1926']: b for b in BR}
for e in D: e['_v'] = tv(R(e), A33[e['haz1933']])
med = lambda x: (lambda y: round(statistics.median(y), 3) if y else None)([v for v in x if v is not None])
sc = {}; GR = {}
for mm in [50, 100, 200, 500]:
    C = collections.defaultdict(list)
    for e in D:
        x, y = F(e['lon'], e['lat']); C[(int(x // mm), int(y // mm))].append(e)
    feat = []
    for kk, RR in C.items():
        nn = len(RR)
        if nn < 5: continue
        p = dict(n=nn, ceg=round(100 * sum(e['tulajdonos_tipus'] == 'ceg' for e in RR) / nn, 1), kozt=round(100 * sum(e['tulajdonos_tipus'] == 'kozt' for e in RR) / nn, 1),
                 em=med([e.get('emelet') for e in RR]), ak17=med([e.get('ak_aranykorona') for e in RR]), v26=round(100 * sum(e['_v'] for e in RR) / nn, 1), m=mm)
        b = [BRd[e['haz_id']]['arany_33_17'] for e in RR if e['haz_id'] in BRd]
        if len(b) >= 5: p['b33'] = med(b)
        x0, y0 = kk[0] * mm, kk[1] * mm; cs = [Bk(x0, y0), Bk(x0 + mm, y0), Bk(x0 + mm, y0 + mm), Bk(x0, y0 + mm)]
        cs = [[round(a, 6), round(c2, 6)] for a, c2 in cs]
        feat.append({'type': 'Feature', 'id': len(feat), 'properties': dict(p, id=len(feat)), 'geometry': {'type': 'Polygon', 'coordinates': [cs + [cs[0]]]}})
    json.dump({'type': 'FeatureCollection', 'meret': mm, 'features': feat}, open(OUT + f'haz26_{mm}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    sc[f'cella_{mm}'] = len(feat)
sc['terkepezett'] = len(D); sc['valt_1926_1933'] = round(100 * sum(e['_v'] for e in D) / len(D), 1)
json.dump(sc, open(OUT + '177c_stat.json', 'w'), ensure_ascii=False, indent=1)
if MODE == 'javit': json.dump(dict(st), open(OUT + 'H008_1926_stat.json', 'w'), ensure_ascii=False, indent=1)
print(dict(st), S['valt_1926_1933'], S['proba'], sc)
