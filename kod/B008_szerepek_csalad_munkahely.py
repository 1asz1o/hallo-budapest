"""B008 – A B007 folytatása:
  1. családi és nem családi kötések szétválasztása a közös perekben
  2. az 1919-es szerepek (vöröskatona, házbizalmi, vörösőr, munkástanácstag stb.) kinyerése az ügyleírásokból
  3. munkahelyek és intézmények mint csomópontok (üzem–vádlott–lakóhely)
Bemenet: B003 táblák. Kimenet: out/."""
import csv, json, math, random, re, sys, os, collections, statistics
sys.path.insert(0, '/home/claude/bunugy'); sys.path.insert(0, '/home/claude/b007')
from B003_geokod import nkey, hnum, deacc
OUT = '/home/claude/b008/out'; os.makedirs(OUT, exist_ok=True)
SRC = '/home/claude/bunugy/out'
random.seed(2)
S = list(csv.DictReader(open(f'{SRC}/B003_ugy_szemely_geo.csv', encoding='utf-8-sig')))
U = {r['id']: r for r in csv.DictReader(open(f'{SRC}/B003_ugy.csv', encoding='utf-8-sig'))}
for r in S: r['e'] = int(r['ev']) if r['ev'].isdigit() else 0
def kor(e): return '1919–1920' if 1919 <= e <= 1920 else ('1921–1944' if 1921 <= e <= 1944 else ('1945–1949' if 1945 <= e <= 1949 else ''))
def km(a, b): return 6371 * math.hypot(math.radians(b[0] - a[0]) * math.cos(math.radians(47.5)), math.radians(b[1] - a[1]))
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
res = {}

# ---------------------------------------------------------------- 1. család vs. nem család
def vezeteknev(n):
    n = deacc(re.sub(r'\(.*?\)|\bdr\.?\s|\bifj\.?\s|\bid\.?\s|\bözv\.?\s', ' ', n.lower())).strip()
    t = re.findall(r'[a-z]+', n)
    return t[0] if t else ''
def csalad(a, b):
    va, vb = vezeteknev(a['nev']), vezeteknev(b['nev'])
    return bool(va) and va == vb
for K in ('1919–1920', '1921–1944', '1945–1949'):
    g = collections.defaultdict(list)
    for r in S:
        if kor(r['e']) == K: g[r['id']].append(r)
    c = collections.Counter()
    for v in g.values():
        if not 2 <= len(v) <= 9: continue
        for i in range(len(v)):
            for j in range(i + 1, len(v)):
                a, b = v[i], v[j]
                if a['cim_szint'] != 'hazszam' or b['cim_szint'] != 'hazszam': continue
                cs = 'csalad' if csalad(a, b) else 'nem_csalad'
                c[(cs, 'par')] += 1
                if (nkey(a['utca']), hnum(a['hazszam'])) == (nkey(b['utca']), hnum(b['hazszam'])): c[(cs, 'azonos_haz')] += 1
    res[f'csalad_{K}'] = {f'{a}|{b}': v for (a, b), v in sorted(c.items())} | {
        'azonos_haz_csalad_%': round(100 * c[('csalad', 'azonos_haz')] / max(1, c[('csalad', 'par')]), 1),
        'azonos_haz_nem_csalad_%': round(100 * c[('nem_csalad', 'azonos_haz')] / max(1, c[('nem_csalad', 'par')]), 1),
        'csalad_a_parok_kozott_%': round(100 * c[('csalad', 'par')] / max(1, c[('csalad', 'par')] + c[('nem_csalad', 'par')]), 1)}

# ---------------------------------------------------------------- 2. 1919-es szerepek
SZEREP = [('házbizalmi', r'h[aá]z\w*bi?z\w*lmi|házfőbizalmi|házbizalmi|házibzalmi|házbizlami'),
          ('vöröskatona', r'vöröskatona|vörös katona|vöröskatonák'),
          ('vörösőr', r'vörösőr|vörös őr|vörösőrség'),
          ('különítményes (Cserny, Szamuely, Bandl)', r'különítmény|lenin.?fiú'),
          ('munkástanácstag', r'munkástanács|500-as tanács|direktórium'),
          ('üzemi vezető (termelőbiztos, üzemi bizalmi)', r'termelőbiztos|üzemi munkástanácselnök|üzemvezető'),
          ('politikai megbízott, nyomozó', r'politikai megbízott|megbízott|nyomozó|politikai biztos'),
          ('forradalmi törvényszék', r'forradalmi törvényszék|vádbiztos'),
          ('népbiztossági alkalmazott', r'népbiztosság|népbiztos|lakáshivatal|hivatali alkalmazott|tisztviselője'),
          ('szakszervezeti bizalmi', r'szakszervezeti|bizalmi'),
          ('iskola, közoktatás', r'iskolavezető|tanító|iskola|közoktatás'),
          ('pártszervező, agitátor', r'agitátor|pártszervez|propagand|kommunista párt|kmp')]
def szerep(u):
    l = u['leiras'].lower()
    if not re.search(r'1919', l): return ''
    m = re.search(r'augusztus 1\.?\s*(.*)$', l) or re.search(r'1919[^.]*\.\s*(.*)$', l)
    t = m.group(1) if m else l
    for k, rx in SZEREP:
        if re.search(rx, t): return k
    return 'egyéb 1919-es' if t.strip() else ''
sz_ugy = {u: szerep(U[u]) for u in U if U[u]['ev'].isdigit() and 1919 <= int(U[u]['ev']) <= 1924}
res['szerep_ugy'] = collections.Counter(v for v in sz_ugy.values() if v).most_common()
SZ = collections.defaultdict(list)
for r in S:
    s = sz_ugy.get(r['id'])
    if s: SZ[s].append(r)
KER = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']
tab = []
for s, rr in sorted(SZ.items(), key=lambda x: -len(x[1])):
    geo = [r for r in rr if r['lat']]
    kc = collections.Counter(r['kerulet_geo'] for r in geo if r['kerulet_geo'] in KER)
    fc = collections.Counter(fogcsop(r['foglalkozas']) for r in rr if fogcsop(r['foglalkozas']))
    nf = sum(fc.values()) or 1
    age = [int(re.match(r'\d+', r['eletkor']).group()) for r in rr if re.match(r'\d+', r['eletkor'] or '')]
    tab.append({'szerep': s, 'vadlott': len(rr), 'ugy': len({r['id'] for r in rr}), 'geokodolt': len(geo),
                'kerulet_%': {k: round(100 * kc[k] / max(1, sum(kc.values()))) for k in KER if kc[k]},
                'fogl_%': {k: round(100 * v / nf) for k, v in fc.most_common(4)}, 'fogl_n': sum(fc.values()),
                'eletkor_median': statistics.median(age) if age else None,
                'izr_%': round(100 * sum(1 for r in rr if 'izr' in r['vallas'].lower()) / max(1, sum(1 for r in rr if r['vallas'] and 'védett' not in r['vallas']))),
                'vallas_n': sum(1 for r in rr if r['vallas'] and 'védett' not in r['vallas'])})
res['szerepek_tabla'] = tab

# ---------------------------------------------------------------- 3. munkahelyek, intézmények
MH = [('MÁV Északi Főműhely', r'm[aá]v\s*északi\s*főműhely|északi főműhely'), ('MÁV Gépgyár', r'm[aá]v\s*gépgyár'),
      ('MÁV (pályaudvarok, egyéb)', r'm[aá]v|pályaudvar|vasúti'), ('Egyesített Városi Vasutak, villamos', r'városi vasutak|villamos|bszkrt|közúti vasút'),
      ('Ganz-gyárak', r'ganz'), ('Weiss Manfréd, Csepel', r'weiss|csepel'), ('Óbudai Hajógyár', r'hajógyár'), ('Újlaki téglagyár', r'újlaki téglagyár|téglagyár'),
      ('Láng Gépgyár', r'láng'), ('Schlick-Nicholson', r'schlick'), ('Egyesült Izzó', r'izzó|tungsram'), ('Fegyvergyár', r'fegyvergyár'),
      ('Posta, Postatakarékpénztár', r'posta'), ('Fővárosi gázművek, elektromos művek', r'gázgyár|gázmű|elektromos mű|villamosmű'),
      ('Nyomdák, lapkiadók', r'nyomda|athenaeum|pallas|népszava'), ('Malmok', r'malom|gőzmalom'), ('Kórházak', r'kórház'),
      ('Hadügyi Népbiztosság', r'hadügyi népbiztos'), ('Közoktatásügyi Népbiztosság', r'közoktatásügyi népbiztos'),
      ('Belügyi Népbiztosság', r'belügyi népbiztos'), ('Szociális Termelési Népbiztosság', r'szociális termelési|termelési népbiztos'),
      ('Pénzügyi / Kereskedelmi Népbiztosság', r'pénzügyi népbiztos|kereskedelemügyi népbiztos|kereskedelmi népbiztos'),
      ('Lakáshivatal', r'lakáshivatal'), ('Vasas székház, szakszervezetek', r'vasas|szakszervezeti székház'),
      ('Egyéb gyár, üzem', r'\bgyár|\bművek|\büzem\b|telep\b')]
def munkahely(u):
    l = u['leiras'].lower()
    for k, rx in MH:
        if re.search(rx, l): return k
    return ''
mh_ugy = {u: munkahely(U[u]) for u in U if U[u]['ev'].isdigit() and 1917 <= int(U[u]['ev']) <= 1949}
M = collections.defaultdict(list)
for r in S:
    m = mh_ugy.get(r['id'])
    if m: M[m].append(r)
mtab = []
for m, rr in sorted(M.items(), key=lambda x: -len(x[1])):
    geo = [(float(r['lon']), float(r['lat'])) for r in rr if r['lat']]
    if geo:
        cx = statistics.median(p[0] for p in geo); cy = statistics.median(p[1] for p in geo)
        dist = statistics.median(km(p, (cx, cy)) for p in geo)
    else: cx = cy = dist = None
    hz = collections.Counter((nkey(r['utca']), hnum(r['hazszam'])) for r in rr if r['cim_szint'] == 'hazszam')
    mtab.append({'munkahely': m, 'vadlott': len(rr), 'ugy': len({r['id'] for r in rr}), 'geokodolt': len(geo),
                 'evek': collections.Counter(kor(r['e']) or str(r['e']) for r in rr).most_common(3),
                 'lakohely_kozep': [round(cx, 5), round(cy, 5)] if cx else None, 'tav_kozeptol_median_km': round(dist, 2) if dist is not None else None,
                 'kerulet_top': collections.Counter(r['kerulet_geo'] for r in rr if r['kerulet_geo']).most_common(3),
                 'kozos_haz_vadlott': sum(v for v in hz.values() if v >= 2),
                 'fogl_top': collections.Counter(fogcsop(r['foglalkozas']) for r in rr if fogcsop(r['foglalkozas'])).most_common(3)})
res['munkahelyek'] = mtab
# munkahely – szerep kereszttábla (1919–1924)
X = collections.Counter()
for u, m in mh_ugy.items():
    s = sz_ugy.get(u)
    if m and s: X[(m, s)] += 1
res['munkahely_x_szerep'] = [[a, b, n] for (a, b), n in X.most_common(30)]
json.dump(res, open(f'{OUT}/B008_eredmenyek.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=list)
# élek: ügy -> szerep, ügy -> munkahely
with open(f'{OUT}/B008_ugy_szerep_munkahely.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh); w.writerow(['ugy_id', 'jelzet', 'ev', 'szerep_1919', 'munkahely_intezmeny', 'leiras'])
    for u in U:
        s, m = sz_ugy.get(u, ''), mh_ugy.get(u, '')
        if s or m: w.writerow([u, U[u]['jelzet'], U[u]['ev'], s, m, U[u]['leiras']])
for k in ('csalad_1919–1920', 'csalad_1921–1944', 'csalad_1945–1949'): print(k, res[k])
print(res['szerep_ugy'])
for t in tab: print(t)
for t in mtab[:20]: print(t)
print(res['munkahely_x_szerep'][:15])
