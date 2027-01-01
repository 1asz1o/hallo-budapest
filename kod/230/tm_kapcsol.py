# 230 – a részvénytársaságok összevetése a Tőzsdemúzeum adataival (évvégi árfolyamok 1906–1948; kibocsátói adatlapok)
import json, re, unicodedata, csv
from rapidfuzz import fuzz
D = '/home/claude/fs/rt/'
U = json.load(open(D + 'wiki_u.json'))
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
GEN = set('es a az r t rt reszvenytarsasag reszv tars tarsasag tarsulat elsobbsegi torzsreszveny torzs evi kibocsatas hatarid hataridos elvezeti jegy ag'.split())
ABBR = {'magy': 'magyar', 'bpest': 'budapest', 'tak': 'takarekpenztar', 'takarekp': 'takarekpenztar', 'keresk': 'kereskedelmi', 'altal': 'altalanos', 'alt': 'altalanos',
        'orsz': 'orszagos', 'kozp': 'kozponti', 'vill': 'villamos', 'egy': 'egyesult', 'fov': 'fovarosi', 'czement': 'cement', 'czukor': 'cukor', 'porczelan': 'porcelan',
        'serfozode': 'serfozde', 'reszvenyserfozode': 'reszveny serfozde', 'reszvenyserfozoede': 'reszveny serfozde', 'gozmaloin': 'gozmalom', 'hengermalom': 'hengermalom'}
def toks(s):
    s = fold(s).replace('t.-p', 'takarekpenztar').replace('-', ' ')
    w = [ABBR.get(x, x) for x in re.split(r'[^a-z0-9]+', s) if x]
    return [x for x in ' '.join(w).split() if x not in GEN and not re.fullmatch(r'\d+', x)]
def sc(a, b):
    A, B = toks(a), toks(b)
    if not A or not B: return 0
    def m(x, L): return any(x == y or (len(x) >= 4 and len(y) >= 4 and (x.startswith(y[:5]) or y.startswith(x[:5]))) or fuzz.ratio(x, y) >= 85 for y in L)
    ra = sum(m(x, B) for x in A) / len(A); rb = sum(m(y, A) for y in B) / len(B)
    return min(ra, rb) * 0.6 + max(ra, rb) * 0.4
ARAK = list(csv.DictReader(open(D + 'tozsdemuzeum_evvegi_arak_1906_1948.tsv', encoding='utf-8'), delimiter='\t'))
KIB = list(csv.DictReader(open(D + 'tozsdemuzeum_kibocsatok_alapitas_megszunes.tsv', encoding='utf-8'), delimiter='\t'))
out = {}
for u in U:
    q = u['q2']; best = []
    for r in ARAK:
        s = sc(q, r['nev'])
        if s >= 0.75: best.append((s, 'ar', r))
    for r in KIB:
        s = sc(q, r['nev'])
        if s >= 0.75: best.append((s, 'kib', r))
    if best:
        ar = [b for b in best if b[1] == 'ar']; kib = [b for b in best if b[1] == 'kib']
        top = max(b[0] for b in best)
        ar = [b for b in ar if b[0] >= top - 0.1]; kib = [b for b in kib if b[0] >= top - 0.1]
        out[str(u['g'])] = {'q': q, 'pont': round(top, 2),
                            'arfolyam': [[b[2]['nev'], int(b[2]['elso_ev']), int(b[2]['utolso_ev']), round(b[0], 2)] for b in ar],
                            'kibocsato': [[b[2]['nev'], b[2]['alapitas'], b[2]['megszunes'], round(b[0], 2)] for b in kib]}
json.dump(out, open(D + 'tm_kapcsolat_nyers.json', 'w'), ensure_ascii=False, indent=0)
print('találat', len(out), 'a', len(U), 'társaságból')
for g, v in sorted(out.items(), key=lambda x: x[1]['pont']):
    print(v['pont'], '|', v['q'][:45], '→', [a[0][:45] + f" {a[1]}-{a[2]}" for a in v['arfolyam']][:3], [k[0][:35] + f" {k[1]}-{k[2]}" for k in v['kibocsato']][:2])
