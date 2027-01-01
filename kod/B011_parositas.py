"""B011 – BFL vádlottak párosítása a telefonkönyvekkel és a háztulajdonosi jegyzékekkel.

Szabály (szigorú): azonos név (vezetéknév + első utónév, normalizálva) ÉS azonos cím
(azonos utcanév + azonos első házszám, korabeli vagy mai utcanéven; vagy mindkettő
házszám-pontos geokódja ≤ 20 m), ÉS a forrás éve legfeljebb 7 évre van az ügy évétől.
Háztartás: azonos vezetéknév, azonos cím, más utónév (családtag a telefon gazdája).
Véletlen várakozás: a nevek korszakon belüli összekeverése (10 permutáció).

Használat: python B011_parositas.py <B003_ugy_szemely_geo.csv> <AI_BP_TELEFON gyökér> <kimenet mappa>
"""
import csv, os, re, sys, json, math, random, unicodedata, collections

SRC, ROOT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
G = os.path.join(ROOT, '05_geokodolas'); I = os.path.join(ROOT, '12_ingatlan_cimtar')

def deacc(s):
    s = unicodedata.normalize('NFKD', s or '')
    return ''.join(c for c in s if not unicodedata.combining(c)).lower()

TITLES = {'dr', 'ifj', 'id', 'ozv', 'vitez', 'br', 'baro', 'grof', 'nehai', 'neje', 'tsai', 'tarsai', 'es',
          'kir', 'cs', 'udv', 'szall', 'oki', 'okl', 'mernok', 'prof', 'tanar', 'ny', 'ezr', 'szkv'}
def ntok(name):
    n = re.sub(r'\(.*?\)', ' ', name or '')
    n = deacc(n).replace('cz', 'c')
    t = [w for w in re.findall(r'[a-z]+', n) if w not in TITLES and len(w) > 1]
    return t
def nkey(name):
    t = ntok(name)
    return ' '.join(t[:2]) if len(t) >= 2 else ''
def fam(name):
    t = ntok(name); return t[0] if t else ''

TYP = [(r'(korut|krt)$', 'k'), (r'(ter|tere)$', 't'), (r'(utca|ucca|u)$', 'u'), (r'(ut|utja|uti)$', 'ut'),
       (r'(rakpart|rkp)$', 'r'), (r'(fasor)$', 'f'), (r'(koz)$', 'z'), (r'(sor|setany|lepcso|dulo|liget|telep|sugarut)$', 'x')]
def skey(s):
    s = deacc(s).replace('cz', 'c')
    s = re.sub(r'^\s*[ivx]+\.?\s*(ker\.?|kerulet)?\s*,?\s*', '', s) if re.match(r'^\s*[ivx]+[\.,\s]', s) else s
    w = re.findall(r'[a-z]+', s)
    if not w: return None
    typ = ''
    for rx, k in TYP:
        if re.fullmatch(rx, w[-1]):
            typ = k; w = w[:-1]; break
    base = ''.join(w)
    return (base, typ) if base else None
def hnum(s):
    m = re.search(r'\d+', s or ''); return m.group(0).lstrip('0') if m else ''
def split_addr(a):
    """'V., Honvéd-utca 8' -> ('Honvéd-utca', '8')"""
    a = (a or '').strip()
    m = re.search(r'\d', a)
    if not m: return a, ''
    st = a[:m.start()]
    st = re.sub(r'^\s*[IVX]+\s*[\.,]\s*', '', st)
    return st.strip(' ,.'), hnum(a[m.start():])

def locs(*pairs):
    """(utcanév, házszám) párokból kulcsok halmaza"""
    out = set()
    for st, hs in pairs:
        k = skey(st) if st else None; h = hnum(hs) if hs else ''
        if k and h: out.add((k[0], k[1], h))
    return out
def same_loc(A, B):
    for b0, t0, h0 in A:
        for b1, t1, h1 in B:
            if b0 == b1 and h0 == h1 and (t0 == t1 or not t0 or not t1): return True
    return False
def km(a, b):
    return 6371 * math.hypot(math.radians(b[0] - a[0]) * math.cos(math.radians(47.5)), math.radians(b[1] - a[1]))

# ---------------------------------------------------------------- források
def fl(x):
    try: return float(x)
    except: return None
SRCS = []   # (év, fajta, név, lockulcsok, (lat,lon) vagy None)
def add(ev, fajta, name, lk, ll):
    if not lk and not ll: return
    for part in re.split(r'\s+és\s+|\s*,\s*', name or '')[:3] if fajta == 'tulajdonos' else [name]:
        k = nkey(part)
        if k: SRCS.append((ev, fajta, k, fam(part), frozenset(lk), ll))

def rd(p, d=';'):
    return csv.DictReader(open(p, encoding='utf-8-sig'), delimiter=d)
TK = [(1906, '1906/068_BPTEL_1906-11_geokodolt.csv'), (1917, '1917/075_BPTEL_1917_geokodolt.csv'),
      (1929, '035_BPTEL_1929-05_geokodolt.csv'), (1936, '1936/077_BPTEL_1936_geokodolt.csv'),
      (1945, '1945/196_BPTEL_1945_geokodolt.csv'), (1946, '1946/196_BPTEL_1946_geokodolt.csv'),
      (1947, '1947/196_BPTEL_1947_geokodolt.csv'), (1948, '1948/077_BPTEL_1948_geokodolt.csv'),
      (1949, '1949/077_BPTEL_1949_geokodolt.csv'), (1950, '1950/077_BPTEL_1950_geokodolt.csv')]
n_tk = collections.Counter()
for ev, f in TK:
    for r in rd(os.path.join(G, f)):
        if ev == 1929 and r.get('type') not in ('fo', 'al'): continue
        nm = r.get('nev') or r.get('teljes_nev') or ''
        if ev in (1906, 1917): nm = r['teljes_nev']
        nm = nm.split(',')[0]
        st, hs = r.get('utca') or '', r.get('hsz') or r.get('hazszam') or ''
        if not st and r.get('cim'): st, hs = split_addr(r['cim'])
        mu = r.get('mai_utca') or r.get('geo_mai_utca') or ''
        lk = locs((st, hs), (mu, hs))
        pr = r.get('geo_pontossag')
        la, lo = fl(r.get('lat') or r.get('geo_lat')), fl(r.get('lon') or r.get('geo_lon'))
        ll = (la, lo) if pr == 'hazszam' and la else None
        b = len(SRCS); add(ev, 'telefon', nm, lk, ll); n_tk[ev] += len(SRCS) - b
# háztulajdonosok: a birtokolt ház címe és a tulajdonos lakcíme is lakóhely-jelölt
n_ht = collections.Counter()
for ev, f, d, lakf in [(1926, '177_haztulajdonosok_1926.csv', ';', 'tulajdonos_lakcim'), (1931, '174_hazjegyzek_1931.csv', ';', None),
                       (1933, '048_haztulajdonosok_1933.csv', ';', 'tulajdonos_lakcim'), (1942, '172_ingatlanok_1942.csv', ',', 'tulajdonos_lakcim'),
                       (1938, '173_haztulajdonosok_1938.csv', ';', 'lakcim')]:
    for r in rd(os.path.join(I, f), d):
        nm = r.get('tulajdonos_nev') or ''
        if not nm or r.get('tulajdonos_tipus') in ('ceg', 'kozt', 'fovaros'): continue
        haz = (r.get('utca') or '', r.get('hazszam') or '')
        lak = r.get(lakf) if lakf else ''
        pairs = []
        if haz[0]: pairs.append(haz)
        if lak and 'ugyanott' not in lak.lower(): pairs.append(split_addr(lak))
        la, lo = fl(r.get('lat')), fl(r.get('lon'))
        ll = (la, lo) if r.get('geo_pontossag') == 'hazszam' and la else None
        b = len(SRCS); add(ev, 'tulajdonos', nm, locs(*pairs), ll); n_ht[ev] += len(SRCS) - b
print('források', dict(n_tk), dict(n_ht), len(SRCS))

by_name = collections.defaultdict(list)
by_fam = collections.defaultdict(list)
for s in SRCS:
    by_name[s[2]].append(s); by_fam[s[3]].append(s)

# ---------------------------------------------------------------- vádlottak
def kor(e):
    return ('1906–1918' if e < 1919 else '1919–1920' if e <= 1920 else '1921–1944' if e <= 1944
            else '1945–1949' if e <= 1949 else '1950–1957')
V = []
for r in csv.DictReader(open(SRC, encoding='utf-8-sig')):
    if r['cim_szint'] != 'hazszam' or 'védett' in r['nev'] or not r['ev'].isdigit(): continue
    e = int(r['ev'])
    if e > 1957: continue
    lk = locs((r['utca'], r['hazszam']), (r['geo_mai_utca'], r['hazszam']))
    la, lo = fl(r['lat']), fl(r['lon'])
    V.append(dict(r=r, ev=e, kor=kor(e), k=nkey(r['nev']), f=fam(r['nev']), lk=lk,
                  ll=(la, lo) if r['geo_pontossag'] == 'hazszam' and la else None))
print('vádlottak címmel', len(V), collections.Counter(v['kor'] for v in V))

W = 7
def loc_ok(v, s):
    if same_loc(v['lk'], s[4]): return True
    return bool(v['ll'] and s[5] and km(v['ll'], s[5]) <= 0.02)
def match(v, k=None):
    k = k or v['k']; res = {'telefon': None, 'tulajdonos': None}
    for s in by_name.get(k, ()):
        if abs(s[0] - v['ev']) <= W and loc_ok(v, s):
            cur = res[s[1]]
            if cur is None or abs(s[0] - v['ev']) < abs(cur - v['ev']): res[s[1]] = s[0]
    return res
def household(v):
    for s in by_fam.get(v['f'], ()):
        if s[1] == 'telefon' and s[2] != v['k'] and abs(s[0] - v['ev']) <= W and loc_ok(v, s): return True
    return False
def has_source(v, fajta):
    return any(abs(y - v['ev']) <= W for y in ({1906, 1917, 1929, 1936, 1945, 1946, 1947, 1948, 1949, 1950} if fajta == 'telefon'
                                                   else {1926, 1931, 1933, 1938, 1942}))

for v in V:
    m = match(v); v['tel'] = m['telefon']; v['tul'] = m['tulajdonos']
    v['hh'] = (not v['tel']) and household(v)

# ---------------------------------------------------------------- véletlen várakozás
random.seed(11)
perm = collections.defaultdict(lambda: collections.Counter())
for it in range(10):
    for K in set(v['kor'] for v in V):
        grp = [v for v in V if v['kor'] == K]
        ks = [v['k'] for v in grp]; random.shuffle(ks)
        for v, k in zip(grp, ks):
            if v['k'] == k: continue
            m = match(v, k)
            perm[K]['tel'] += bool(m['telefon']); perm[K]['tul'] += bool(m['tulajdonos'])

# ---------------------------------------------------------------- összesítés
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
FOG = [('ipari munkás, segéd', r'munkás|segéd|lakatos|esztergály|szerelő|kovács|asztalos|nyomdász|szedő|cipész|szabó|kőműves|ács|festő|bádogos|vasöntő|gépész|kazán|fűtő|napszámos|kocsis|sofőr|soffőr'),
       ('tanító, tanár', r'tanító|tanár'), ('hivatalnok, tisztviselő', r'hivatalnok|tisztviselő|könyvelő|irodai|titkár|pénztáros|díjnok|ügynök'),
       ('kereskedő, önálló iparos', r'kereskedő|mester|vendéglős|kocsmáros|gyáros|tulajdonos|vállalkozó'),
       ('újságíró, író, művész', r'újságíró|hírlapíró|író|szerkesztő|művész|színész|zenész'), ('jogász, orvos, mérnök', r'ügyvéd|orvos|mérnök|gyógyszerész|jogász|bíró|ügyész'),
       ('katona, rendőr', r'katona|tiszt\b|őrmester|rendőr|csendőr|honvéd|hadnagy|százados'), ('vasutas, postás, közalkalmazott', r'vasut|máv|posta|villamos|kalauz|altiszt|szolga|közalkalmazott'),
       ('háztartás, cseléd', r'háztartás|cseléd|szakácsnő|mosónő|varrónő|házvezető')]
def fogcsop(f):
    f = (f or '').lower()
    if not f or 'védett' in f: return ''
    for k, rx in FOG:
        if re.search(rx, f): return k
    return 'egyéb'
szerep = {}
p8 = '/home/claude/b008/out/B008_ugy_szerep_munkahely.csv'
if os.path.exists(p8):
    for r in csv.DictReader(open(p8, encoding='utf-8-sig')): szerep[r['ugy_id']] = r['szerep_1919']

def rate(vs, key, fajta):
    base = [v for v in vs if has_source(v, fajta)]
    n = sum(1 for v in base if v[key]); return dict(n=len(base), talalat=n, arany=round(100 * n / len(base), 2) if base else None)
R = {'szabaly': 'név (vezetéknév+első utónév) + azonos cím (utca+házszám vagy ≤20 m) + forrásév ±7 év',
     'forrasok': {'telefonkonyv': dict(n_tk), 'haztulajdonos': dict(n_ht)}, 'korszak': {}, 'vadkategoria': {}, 'foglalkozas': {}, 'szerep_1919': {}}
for K in sorted(set(v['kor'] for v in V)):
    vs = [v for v in V if v['kor'] == K]
    t = rate(vs, 'tel', 'telefon'); o = rate(vs, 'tul', 'tulajdonos'); h = rate(vs, 'hh', 'telefon')
    t['veletlen'] = round(100 * perm[K]['tel'] / 10 / t['n'], 3) if t['n'] else None
    if o['n']: o['veletlen'] = round(100 * perm[K]['tul'] / 10 / o['n'], 3)
    R['korszak'][K] = dict(vadlott_cimmel=len(vs), telefon=t, haztartas_telefon=h, haztulajdonos=o)
    R['vadkategoria'][K] = {c: rate([v for v in vs if v['r']['kategoria'] == c], 'tel', 'telefon')
                           for c in sorted(set(v['r']['kategoria'] for v in vs)) if sum(1 for v in vs if v['r']['kategoria'] == c) >= 100}
    R['foglalkozas'][K] = {c: rate([v for v in vs if fogcsop(v['r']['foglalkozas']) == c], 'tel', 'telefon')
                           for c in sorted(set(fogcsop(v['r']['foglalkozas']) for v in vs) - {''}) if sum(1 for v in vs if fogcsop(v['r']['foglalkozas']) == c) >= 80}
vs = [v for v in V if v['kor'] == '1919–1920']
for c in sorted(set(szerep.get(v['r']['id'], '') for v in vs) - {''}):
    g = [v for v in vs if szerep.get(v['r']['id']) == c]
    if len(g) >= 60: R['szerep_1919'][c] = dict(telefon=rate(g, 'tel', 'telefon'), haztulajdonos=rate(g, 'tul', 'tulajdonos'))

json.dump(R, open(os.path.join(OUT, 'B011_eredmenyek.json'), 'w'), ensure_ascii=False, indent=1)
with open(os.path.join(OUT, 'B011_parositasok.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh)
    w.writerow(['ugy_id', 'sorszam', 'nev', 'ev', 'kategoria', 'foglalkozas', 'lakcim', 'telefon_ev', 'haztulajdonos_ev', 'haztartas_telefon'])
    for v in V:
        if v['tel'] or v['tul'] or v['hh']:
            r = v['r']; w.writerow([r['id'], r['sorszam'], r['nev'], v['ev'], r['kategoria'], r['foglalkozas'], r['lakcim_nyers'], v['tel'] or '', v['tul'] or '', int(v['hh'])])
print(json.dumps(R['korszak'], ensure_ascii=False, indent=1))
