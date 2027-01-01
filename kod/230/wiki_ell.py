# 230 – független ellenőrzés I.: Wikipédia (hu, de). Jelöltek keresése, szűrése, szócikk-kivonat és infobox letöltése.
import json, re, time, unicodedata, urllib.request, urllib.parse, sys, os
from rapidfuzz import fuzz
U = json.load(open('/home/claude/fs/rt/wiki_u.json'))
OUT = '/home/claude/fs/rt/wiki_nyers.json'
R = json.load(open(OUT)) if os.path.exists(OUT) else {}
UA = {'User-Agent': 'HalloBudapestResearch/1.0 (historical research; contact via claude.ai)', 'Api-User-Agent': 'HalloBudapestResearch/1.0'}
def api(lang, **p):
    p.update(format='json', formatversion=2)
    u = f'https://{lang}.wikipedia.org/w/api.php?' + urllib.parse.urlencode(p)
    global LAST
    for t in range(5):
        w = 0.35 - (time.time() - LAST)
        if w > 0: time.sleep(w)
        LAST = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(3 + 2 * t); continue
            return None
        except Exception: time.sleep(2)
    return None
LAST = 0
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
GEN = set('es a az r t rt reszvenytarsasag tarsasag tarsulat magyar budapesti budapest elso pesti hazai altalanos gyar gyara vallalat und der die das ag aktiengesellschaft'.split())
def dw(s): return {w for w in re.split(r'[^a-z0-9]+', fold(s)) if len(w) > 3 and w not in GEN}
def jo_cim(q, t):
    a, b = dw(q), dw(re.sub(r'\(.*?\)', '', t))
    if not a or not b: return 0
    hit = sum(any(fuzz.ratio(x, y) >= 82 or (len(x) > 5 and (y.startswith(x[:6]) or x.startswith(y[:6]))) for y in b) for x in a)
    return hit / len(a) * (0.5 + 0.5 * min(1, hit / len(b)))
for n, u in enumerate(U):
    g = str(u['g'])
    if g in R: continue
    q = u['q2']; cand = {}
    for lang in ('hu', 'de'):
        j = api(lang, action='opensearch', search=q, limit=5) if False else None
        o = api(lang, action='query', list='prefixsearch', pssearch=q[:60], pslimit=5)
        s = api(lang, action='query', list='search', srsearch=q, srlimit=5, srprop='') if lang == 'hu' else None
        for t in [x['title'] for x in ((o or {}).get('query', {}).get('prefixsearch', []))] + [x['title'] for x in ((s or {}).get('query', {}).get('search', []))]:
            sc = jo_cim(q, t)
            if sc >= 0.6: cand[(lang, t)] = max(sc, cand.get((lang, t), 0))
    best = sorted(cand.items(), key=lambda x: -x[1])[:2]
    cikk = []
    for (lang, t), sc in best:
        e = api(lang, action='query', prop='extracts|revisions', titles=t, explaintext=1, exchars=2500, rvprop='content', rvslots='main', rvsection=0, redirects=1)
        try:
            pg = e['query']['pages'][0]; wt = pg['revisions'][0]['slots']['main']['content'][:4000]
            cikk.append({'lang': lang, 'cim': pg['title'], 'pont': round(sc, 2), 'szoveg': pg.get('extract', '')[:2500], 'infobox': wt})
        except Exception: pass
    R[g] = {'q': q, 'jeloltek': [[l, t, round(s, 2)] for (l, t), s in sorted(cand.items(), key=lambda x: -x[1])[:6]], 'cikkek': cikk}
    if n % 5 == 0:
        json.dump(R, open(OUT, 'w'), ensure_ascii=False)
        print(f'{len(R)}/{len(U)}', flush=True)
json.dump(R, open(OUT, 'w'), ensure_ascii=False); print('kész', len(R), 'szócikkel:', sum(1 for v in R.values() if v['cikkek']))
