# 070 – az 1906-os és az 1929-es előfizetők összekötése (folytonosság: maradt / költözött)
import json, re, math, collections, unicodedata
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode().replace('cz', 'c')
PREF = re.compile(r'^(?:(?:özv|dr|ifj|id|br|báró|gróf|gr)\.?,?\s+)+', re.I)
STOPW = {'es', 'tarsa', 'tarsai', 'fia', 'fiai', 'testverek', 'magyar', 'budapesti', 'rt', 'r', 't', 'a', 'az', 'kir', 'm', 'reszvenytarsasag', 'dr', 'ozv', 'ifj', 'czeg', 'ceg'}

def kulcs(n):
    n = PREF.sub('', (n or '').strip(" .,'\"„«»")).strip()
    n = re.split(r'\s+[–-]\s+|\(|,', n)[0]
    w = [x for x in re.findall(r'[a-z]+', fold(n)) if x not in STOPW and len(x) > 1]
    if len(w) < 2: return None
    return ' '.join(w[:2])

def tav(a, b):
    return math.hypot((a[0] - b[0]) * 111320 * math.cos(math.radians(47.5)), (a[1] - b[1]) * 111320)

E29 = json.load(open('/home/claude/work/site/data/elofizetok_1929.json'))
idx = collections.defaultdict(list)
for i, t in enumerate(E29['tetelek']):
    k = kulcs(t[2] or t[3])
    if k: idx[k].append(i)
T = json.load(open('/home/claude/w06/tetelek_1906_geo.json'))
st = collections.Counter(); egyezes = collections.Counter()
for t in T:
    t['kapcs_1929'] = None; t['kapcs_tav_m'] = None
    if t['szakasz'] != 'budapest': continue
    k = kulcs(t['teljes_nev'])
    c = idx.get(k, []) if k else []
    if not k or not c or len(c) > 6:                      # túl gyakori kulcs (pl. „Kohn Mór”) – nem egyértelmű
        st['nincs' if not c else 'tobbertelmu'] += 1; continue
    if t.get('lat'):
        best = min(c, key=lambda i: tav((t['lon'], t['lat']), E29['tetelek'][i][:2]))
        d = tav((t['lon'], t['lat']), E29['tetelek'][best][:2])
    else:
        best, d = c[0], None
    t['kapcs_1929'] = E29['tetelek'][best][9]; t['kapcs_tav_m'] = None if d is None else round(d)
    st['osszekotve'] += 1
    a29 = E29['tetelek'][best][6]
    if a29 >= 0 and t['agazat'] >= 0: egyezes['egyezik' if a29 == t['agazat'] else 'elter'] += 1
json.dump(T, open('/home/claude/w06/tetelek_1906_geo.json', 'w'), ensure_ascii=False)
d = [t['kapcs_tav_m'] for t in T if t.get('kapcs_tav_m') is not None]
print(dict(st), 'ágazat-egyezés a kapcsolt tételeken:', dict(egyezes))
print('távolság: ≤100 m', sum(x <= 100 for x in d), '| 100–1000 m', sum(100 < x <= 1000 for x in d), '| >1000 m', sum(x > 1000 for x in d))
