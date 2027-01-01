# 194b – évek közti cégkapcsolás a TELJES betűrendes névsorokhoz (a geokódolatlan tételekkel együtt), hogy a „megmaradt” arányt
# ne a térképi réteg hiányos lefedettsége torzítsa. Kapcsolás: (a) hívószám, ahol a két kötet számrendszere azonos (1936, 1948, 1949, 1950:
# hat számjegy), névegyezéssel megerősítve; (b) név: első jelentős szó ≥ 88% hasonló és az első négy szó token_set_ratio ≥ 88.
# Helyben maradt: a B-évi tétel koordinátája ≤ 150 m-re van az A-évitől; elköltözött: > 150 m; ismeretlen: a B-évi tétel nincs geokódolva.
import json, csv, re, math, collections, sys
sys.argv = ['x']; exec(open('/home/claude/work/ceg/194_cegek_idosor.py').read().split('R = collections.defaultdict(list)')[0])
from rapidfuzz import fuzz
O = '/mnt/user-data/outputs/AI_BP_TELEFON/05_geokodolas/'
FAJL = {1906: (O + '1906/068_BPTEL_1906-11_geokodolt.csv', 'teljes_nev', 'szam', 'lat', 'lon'), 1917: (O + '1917/075_BPTEL_1917_geokodolt.csv', 'teljes_nev', 'szam', 'lat', 'lon'),
        1929: (O + '035_BPTEL_1929-05_geokodolt.csv', 'nev', 'szam', 'geo_lat', 'geo_lon'), 1936: (O + '1936/077_BPTEL_1936_geokodolt.csv', 'teljes_nev', 'szam', 'lat', 'lon'),
        1948: (O + '1948/077_BPTEL_1948_geokodolt.csv', 'teljes_nev', 'szam', 'lat', 'lon'), 1949: (O + '1949/077_BPTEL_1949_geokodolt.csv', 'teljes_nev', 'szam', 'lat', 'lon'),
        1950: (O + '1950/077_BPTEL_1950_geokodolt.csv', 'teljes_nev', 'szam', 'lat', 'lon'),
        1945: (O + '1945/196_BPTEL_1945_geokodolt.csv', 'teljes_nev', 'szam', 'lat', 'lon'), 1946: (O + '1946/196_BPTEL_1946_geokodolt.csv', 'teljes_nev', 'szam', 'lat', 'lon'),
        1947: (O + '1947/196_BPTEL_1947_geokodolt.csv', 'teljes_nev', 'szam', 'lat', 'lon')}   # 196
SZAM6 = {1936, 1941, 1945, 1946, 1947, 1948, 1949, 1950}
def szavak(n):
    n = re.sub(r'^[^A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű]*(?:[A-Za-zÁÉÍÓÖŐÚÜŰ]{1,2}[^A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű]+)*', '', n or '')   # OCR-szemét a név elején
    n = re.split(r'\s[–—-]\s', n)[0]   # fiók-, osztályjelölés levágása
    s = fold(n.split(',')[0] if len(n.split(',')[0]) > 6 else n); s = re.sub(r'\(.*?\)', ' ', s); s = RT.sub(' ', s); s = re.sub(r'[^a-z ]', ' ', s)
    return [x for x in s.split() if len(x) > 1 and x not in TOLT][:4]
def dig(t): d = re.sub(r'\D', '', t or ''); return d if len(d) == 6 else ''
def teljes(ev):
    f, kn, ks, kla, klo = FAJL[ev]; out = []
    for r in csv.DictReader(open(f, encoding='utf-8-sig'), delimiter=';'):
        n = (r.get(kn) or '').strip()
        if not n: continue
        try: la, lo = float(r[kla]), float(r[klo])
        except: la = lo = None
        out.append(dict(w=szavak(n), d=dig(r.get(ks)), lat=la, lon=lo))
    return out
TELJ = {ev: teljes(ev) for ev in FAJL}
TELJ[1941] = [dict(w=szavak(t[2]), d=dig(t[5]), lat=t[1], lon=t[0]) for t in json.load(open(S + 'cegek_1941.json'))['tetelek']]
for ev, L in TELJ.items(): print(ev, 'teljes névsor', len(L))
R = {int(k): v for k, v in json.load(open('/home/claude/work/ceg/cegek_evenkent.json')).items()}
def index(L):
    b = collections.defaultdict(list); p = collections.defaultdict(list)
    for j, e in enumerate(L):
        if e['w'] and len(e['w'][0]) >= 4: b[e['w'][0][:3]].append(j)
        if e['d']: p[e['d']].append(j)
    return b, p
def tav(a, b): return 6371000 * math.hypot(math.radians(b[0] - a[0]) * math.cos(math.radians(a[1])), math.radians(b[1] - a[1]))
def keres(r, L, IX, szam):
    w = szavak(r['nev']); b, p = IX
    if szam and r.get('d') and r['d'] in p:
        for j in p[r['d']]:
            if w and L[j]['w'] and fuzz.token_set_ratio(' '.join(w), ' '.join(L[j]['w'])) >= 60: return j
    if not w or len(w[0]) < 4 or len(w) < 2: return None
    best = None; bs = 0
    for j in b.get(w[0][:3], ()):
        v = L[j]['w']
        if fuzz.ratio(w[0], v[0]) < 88: continue
        s = fuzz.token_set_ratio(' '.join(w), ' '.join(v))
        if s >= 88 and s > bs: best, bs = j, s
    return best
# a térképi rétegek hívószáma (a hívószámos kapcsoláshoz)
for ev in (1936, 1945, 1946, 1947, 1948, 1949, 1950):
    d = json.load(open(S + f'elofizetok_{ev}.json')); iT = d['mezok'].index('tel'); iN = d['mezok'].index('nev')
    tel = collections.defaultdict(list)
    for t in d['tetelek']: tel[t[iN]].append(dig(t[iT]))
    for r in R[ev]: r['d'] = (tel.get(r['nev']) or [''])[0]
for t, r in zip([t for t in json.load(open(S + 'cegek_1941.json'))['tetelek']], R[1941]): r['d'] = dig(t[5])
PAROK = [(1906, 1917), (1917, 1929), (1929, 1936), (1936, 1945), (1945, 1947), (1947, 1948), (1936, 1948), (1948, 1949), (1949, 1950)]   # 196: +1936→1945, 1945→1947, 1947→1948
EREDM = {}
for a, b in PAROK:
    szam = a in SZAM6 and b in SZAM6
    IXB = index(TELJ[b]); IXA = index(TELJ[a])
    ki = {}
    for r in R[a]:
        j = keres(r, TELJ[b], IXB, szam)
        if j is None: ki[r['i']] = 'eltunt'; continue
        e = TELJ[b][j]
        ki[r['i']] = 'ismeretlen' if e['lat'] is None or r['lat'] is None else ('helyben' if tav((r['lon'], r['lat']), (e['lon'], e['lat'])) <= 150 else 'elkoltozott')
    uj = {r['i']: keres(r, TELJ[a], IXA, szam) is None for r in R[b]}
    EREDM[f'{a}_{b}'] = dict(ki=ki, uj=uj)
    for kor in ('jogi', 'szak'):
        A = [r for r in R[a] if r[kor]]; B = [r for r in R[b] if r[kor]]
        if not A or not B: continue
        c = collections.Counter(ki[r['i']] for r in A)
        print(a, b, kor, len(A), {k: round(v / len(A), 3) for k, v in c.items()}, 'új B-ben', round(sum(uj[r['i']] for r in B) / len(B), 3))
json.dump(EREDM, open('/home/claude/work/ceg/valtozas.json', 'w'))
