# 106 – a javított utcanevek átvezetése a tételek teljes szövegébe (név-, jelleg- és címmező), a honlapi elofizetok_<év>.json fájlokban
# Ahol a tételbontás a címet a névmezőben hagyta (OCR-hibás sorok), ott is a helyes utcanév jelenjen meg.
# Csere: a 102 (kötetenkénti javítási táblák) és a 103 (1929-es szegmensváltozatok) hibás → helyes párjai; csak a név törzse,
# és csak ha utána kötőjel áll (utcatípus következik), és a hibás törzs nem egy létező helyes utcanév törzse.
import json, csv, glob, re, collections
D = '/home/claude/work/site/data/'
TIP = re.compile(r'[-\s](utcza|utca|út|ut|tér|ter|körút|korut|rakpart|köz|koz|sor|sétány|fasor|lejtő|lépcső|dűlő|u|krt|rkp)\.?$', re.I)
def torzs(u): return TIP.sub('', u or '').strip()
par = {}
for f in glob.glob('/tmp/102/102_utcanev_javitas_*.csv'):
    for r in csv.DictReader(open(f, encoding='utf-8-sig'), delimiter=';'):
        a, b = torzs(r['ocr_alak']), torzs(r['javitott_alak'])
        if a and b and a != b and len(a) >= 4: par[a] = b
for f in json.load(open(D + 'utcak_1929.json'))['features']:
    for v in f['properties'].get('valtozatok', []) or []:
        a, b = torzs(v), torzs(f['properties']['nev'])
        if a and b and a != b and len(a) >= 4: par[a] = b
KEZIK = set()
for r in csv.DictReader(open('/home/claude/work/code/102_kezi_javitasok.csv', encoding='utf-8'), delimiter=';'):
    a, b = torzs(r['ocr_alak']), torzs(r['helyes_alak'])
    if a != b: par[a] = b; KEZIK.add(a)
helyes = {torzs(f['properties']['nev']) for f in json.load(open(D + 'utcak_1929.json'))['features']}
for a in list(par):   # láncok feloldása (A→B, B→C ⇒ A→C), hogy hibás alak ne lehessen cél
    b = par[a]; k = 0
    while b in par and par[b] != b and k < 5: b = par[b]; k += 1
    par[a] = b
par = {a: b for a, b in par.items() if a != b}
import unicodedata
from rapidfuzz.distance import Levenshtein
def fold(x): return unicodedata.normalize('NFKD', x.lower()).encode('ascii', 'ignore').decode()
def tiszta(a): return re.sub(r'^(?:[^\wÁÉÍÓÖŐÚÜŰáéíóöőúüű]+|[IVX]{1,4}\.\s*|[A-ZÁÉÍÓÖŐÚÜŰ]{1,2}\s+)', '', a)
par = {tiszta(a): b for a, b in par.items() if tiszta(a) != b and (tiszta(a) not in helyes or a in KEZIK) and not re.search(r'[\d|]', a) and tiszta(a)[:1].isupper()
       and Levenshtein.distance(fold(tiszta(a)), fold(b)) <= max(2, len(b) // 4)}
rx = re.compile(r'(?<![\wÁÉÍÓÖŐÚÜŰáéíóöőúüű])(' + '|'.join(re.escape(a) for a in sorted(par, key=len, reverse=True)) + r')(?=-|\s+(?:utcza|utca|út|u\.|tér|körút)(?![\wáéíóöőúüű]))')
ELO = re.compile(r'[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]+\s$')
def csere(m):   # többtagú név belsejében nem cserélünk (pl. Szent László-tér ≠ Ulászló)
    e = ELO.search(m.string[max(0, m.start() - 30):m.start()])
    return m.group(0) if e and not re.match(r'(Újpest|Kispest|Rákospalota|Pesterzsébet|Erzsébetfalva|Budafok|Rákospest|Rákoskeresztúr|Pestszentlőrinc|Pestszenterzsébet|Csepel|Mátyásföld|Cinkota|Rákosszentmihály|Sashalom|Budakeszi|Albertfalva|Kelenföld|Óbuda|Zugló|Kőbánya)\s', e.group(0)) else par[m.group(1)]
# névszintű (nem csak utcanévi) egyértelmű OCR-alakok: a „Petőti/Petöti/Petőll/Petőtli/Petöfi” sosem valódi szó → Petőfi; az összetapadt alakok szétválasztva
NEVJAV = [(re.compile(r'(?<![\wÁÉÍÓÖŐÚÜŰáéíóöőúüű])Pet[őö](?:tli|ti|ll|fi)(?=tér|társ|utcza|utca|gyógy)'), 'Petőfi-'),
          (re.compile(r'(?<![\wÁÉÍÓÖŐÚÜŰáéíóöőúüű])Pet[őö](?:tli|ti|ll|fi)(?![\wáéíóöőúüű])'), 'Petőfi'),
          (re.compile(r'(?<![\wÁÉÍÓÖŐÚÜŰáéíóöőúüű])Pet[őö]{1,2}(?:ti|ri|lrt|fil|fit)(?![\wáéíóöőúüű])'), 'Petőfi'),   # kerületjel utáni csonka címalakok, „Petőlrt Múzeum” = Petőfi Irodalmi Múzeum
          (re.compile(r'Petőfi-gyógy'), 'Petőfi gyógy')]
def nevjav(x):
    k = 0
    for r, u in NEVJAV: x, n = r.subn(u, x); k += n
    return x, k
st = collections.Counter()
for ev in (1906, 1917, 1929, 1936, 1948, 1949, 1950):
    p = D + f'elofizetok_{ev}.json'; E = json.load(open(p))
    for t in E['tetelek']:
        for i in (2, 3, 4):
            if t[i] and isinstance(t[i], str):
                u, n = rx.subn(csere, t[i])
                u, k = nevjav(u); n += k
                if n: t[i] = u; st[ev] += n
    json.dump(E, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(par), 'javítási pár;', dict(st))
