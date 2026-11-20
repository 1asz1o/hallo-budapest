# 048 – utcafejek illesztése a kötet saját utcamutatójához (819–838. o.)
import re, json, difflib, unicodedata, collections, glob
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
SRC = '/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/szoveg/'
L = []
for f in sorted(glob.glob(SRC + 'ingatlan1933_8*.txt')):
    pg = None
    for l in open(f, encoding='utf-8'):
        m = re.match(r'=====OLDAL (\d+)', l)
        if m: pg = int(m.group(1)); continue
        if pg and pg >= 819: L.append(l.strip())
ROMFIX = [(r'\bVili\b', 'VIII'), (r'\bVIll\b', 'VIII'), (r'\bVlII\b', 'VIII'), (r'\bIli\b', 'III'), (r'\bIll\b', 'III'), (r'\blll\b', 'III'), (r'\bVil\b', 'VII'), (r'\bVll\b', 'VII'),
          (r'\bIi\b', 'II'), (r'\bli\b', 'II'), (r'\bIV\b', 'IV'), (r'\bIX\b', 'IX'), (r'\b1X\b', 'IX'), (r'\b1\b(?=\s*[,.]?\s*\d)', 'I'), (r'\bi\b(?=\s*[,.]?\s*\d)', 'I')]
pat = re.compile(r'^(.+?)\s*[,.;]?\s*\b(VIII|VII|VI|IV|IX|V|X|III|II|I)\s*[,.\-*v]?\s*(\d+)')
idx = []; buf = ''
for l in L:
    if not l or 'TARTALOM' in l or 'betűsoros' in l or 'Sorrend' in l or re.fullmatch(r'[—\-\s\d]+', l): buf = ''; continue
    s = (buf + ' ' + l).strip() if buf else l
    for a, b in ROMFIX: s = re.sub(a, b, s)
    m = pat.match(s)
    if m:
        idx.append((m.group(2), m.group(1).strip(' ,.;'))); buf = ''
    elif re.search(r'\b(VIII|VII|VI|IV|IX|V|X|III|II|I)\s*,?\s*$', s) or re.search(r'[a-zé]-$', s) or not re.search(r'\d', s):
        buf = s
    else: buf = ''
idx = sorted(set(idx))
def skel(n):
    n = fold(n)
    n = re.sub(r'[^a-z ]', ' ', n)
    n = re.sub(r'\b(utca|ucca|utea|ntca|u|uica|atca)\b', ' u ', n)
    n = re.sub(r'\b(ut|utja|nt|ui|iet|uf)\b', ' ut ', n)
    n = re.sub(r'(utca|ucca|utea|ntca)$', ' u', n); n = re.sub(r'(ut|utja)$', ' ut', n)
    n = re.sub(r'\bkorut\b|\bkrt\b', ' krt ', n)
    return re.sub(r'\s+', '', n)
byd = collections.defaultdict(list)
for k, n in idx: byd[k].append((skel(n), n))
def snap(ker, name):
    s = skel(name); best = (0, None)
    for sk, n in byd.get(ker, []):
        r = difflib.SequenceMatcher(None, s, sk).ratio()
        if r > best[0]: best = (r, n)
    return best
if __name__ == '__main__':
    print(len(idx), collections.Counter(k for k, _ in idx))
    D = json.load(open('/home/claude/work/ing/ing1933.json'))
    res = {}
    for h in D['heads']:
        r, n = snap(h['kerulet'], h['utca']); res[h['kerulet'] + '|' + h['utca']] = (n if r >= 0.72 else None, round(r, 2))
    c = collections.Counter('ok' if v[0] else 'nincs' for v in res.values()); print(c)
    for k, v in list(res.items())[::40]: print(k, '->', v)
    print([ (k,v) for k,v in res.items() if not v[0]][:30])
    json.dump(dict(index=idx, illesztes=res), open('/home/claude/work/ing/utcaindex.json', 'w'), ensure_ascii=False)
