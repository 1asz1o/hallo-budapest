# 232 – továbbélési jelzők, összesítő tábla, ellenőrzött vezetői kapcsolatok átvitele, Tőzsdemúzeum-párosítás a kézi kanonikus táblán
import json, re, csv, unicodedata, collections
from rapidfuzz import fuzz
F = '/home/claude/fs/rt232/rt_kanonikus_232.json'; D = '/home/claude/fs/rt/'
canon = json.load(open(F))
AG = ['Pénzintézet','Egyéb ipar','Bánya, petróleum','Közlekedés','Malom-, sör-, cukor-, élelmiszeripar','Vas-, gép-, villamossági ipar','Építőipar','Kereskedelem, vegyes','Biztosító','Nyomdaipar']
# 1) jelzők – a 229-es szabály változatlanul
for c in canon:
    t = c.get('tovabb', {}); s = {int(k) for k in ('1917','1921','1929','1936','1941') if k in t}
    hz = {int(y) for y in c.get('hazak', {})}
    kj = None
    if 'kj' in t:
        try: kj = (int(t['kj']['elso']), int(t['kj']['utolso']))
        except (TypeError, ValueError): kj = None
    allv = s | hz | (set(kj) if kj else set())
    c['_1917'] = bool(s & {1917, 1921} or hz)
    c['_1929'] = bool(s & {1929, 1936, 1941} or 'kj' in t or 1933 in hz)
    c['_1936'] = any(v >= 1936 for v in allv)
    c['_1941'] = any(v >= 1941 for v in allv)
# tőkeharmadok (legnagyobb tőke 1906–1909)
tk = sorted(c['toke_max'] for c in canon if c['toke_max'])
q1, q2 = tk[len(tk)//3], tk[2*len(tk)//3]
for c in canon:
    v = c['toke_max']; c['toke_harmad'] = 'ismeretlen' if not v else ('kicsi' if v < q1 else ('közepes' if v < q2 else 'nagy'))
rows = []
def sor(cs, kat, L):
    rows.append({'csoport': cs, 'kategoria': kat, 'n': len(L), **{y: sum(c['_'+y] for c in L) for y in ('1917','1929','1936','1941')}})
sor('ossz', 'mind', canon)
for h in ('nagy','közepes','kicsi','ismeretlen'): sor('toke', h, [c for c in canon if c['toke_harmad'] == h])
for i, a in enumerate(AG): sor('agazat', a, [c for c in canon if c['ag'] == i])
json.dump({'tablazat': rows, 'tercilis_hatarok': [q1, q2]}, open('/home/claude/fs/rt232/rt_tovabbeles_osszesites_232.json','w'), ensure_ascii=False, indent=1)
for r in rows: print(r)
# 2) ellenőrzött vezetői kapcsolatok átvitele a 229-es honlapadatból (név szerinti párosítás)
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii','ignore').decode()
nn = lambda s: re.sub(r'\s+',' ', re.sub(r'[^a-z0-9 ]',' ', re.sub(r'r\.\s*-?\s*t\.?', ' ', fold(s)))).strip()
old = json.load(open('/home/claude/fs/srv/data/reszvenytarsasagok_1906_1909.json'))
CN = [nn(c['nev']) for c in canon]
nv = 0; nem = []
for t in old['tetelek']:
    v = (t[8] or {}).get('v')
    if not v: continue
    best = max(range(len(canon)), key=lambda j: (fuzz.token_sort_ratio(nn(t[2]), CN[j]), -abs((canon[j]['alapitas'] or 0) - (t[4] or 0))))
    sc = fuzz.token_sort_ratio(nn(t[2]), CN[best])
    if sc >= 85 and abs((canon[best]['alapitas'] or 0) - (t[4] or 0)) <= 1:
        canon[best].setdefault('vezetok', []).extend(v); nv += len(v)
    else: nem.append((t[2], canon[best]['nev'], sc))
print('vezetői kapcsolat átvive', nv, 'társaság', sum('vezetok' in c for c in canon), 'nem párosítható', nem)
# 3) Tőzsdemúzeum – a 230-as pontozás, a gépi letöltésből, QUOTE_NONE beolvasással
GEN = set('es a az r t rt reszvenytarsasag reszv tars tarsasag tarsulat elsobbsegi torzsreszveny torzs evi kibocsatas hatarid hataridos elvezeti jegy ag'.split())
ABBR = {'magy':'magyar','bpest':'budapest','tak':'takarekpenztar','takarekp':'takarekpenztar','keresk':'kereskedelmi','altal':'altalanos','alt':'altalanos','orsz':'orszagos','kozp':'kozponti','vill':'villamos','egy':'egyesult','fov':'fovarosi','czement':'cement','czukor':'cukor','porczelan':'porcelan','serfozode':'serfozde','reszvenyserfozode':'reszveny serfozde','gozmaloin':'gozmalom'}
def toks(s):
    s = fold(s).replace('t.-p', 'takarekpenztar').replace('-', ' ')
    w = [ABBR.get(x, x) for x in re.split(r'[^a-z0-9]+', s) if x]
    return [x for x in ' '.join(w).split() if x not in GEN and not re.fullmatch(r'\d+', x)]
def sc(a, b):
    A, B = toks(a), toks(b)
    if not A or not B: return 0
    m = lambda x, L: any(x == y or (len(x) >= 4 and len(y) >= 4 and (x.startswith(y[:5]) or y.startswith(x[:5]))) or fuzz.ratio(x, y) >= 85 for y in L)
    ra = sum(m(x, B) for x in A) / len(A); rb = sum(m(y, A) for y in B) / len(B)
    return min(ra, rb) * 0.6 + max(ra, rb) * 0.4
rd = lambda f: list(csv.DictReader(open(D + f, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
ARAK = rd('tozsdemuzeum_evvegi_arak_1906_1948_GEPI.tsv'); KIB = rd('tozsdemuzeum_kibocsatok_alapitas_megszunes_GEPI.tsv')
print('árfolyamsor', len(ARAK), 'kibocsátó', len(KIB))
jel = []
for i, c in enumerate(canon):
    best = [(sc(c['nev'], r['nev']), 'ar', r) for r in ARAK] + [(sc(c['nev'], r['nev']), 'kib', r) for r in KIB]
    best = [b for b in best if b[0] >= 0.75]
    if not best: continue
    top = max(b[0] for b in best); best = [b for b in best if b[0] >= top - 0.1]
    jel.append({'i': i, 'nev': c['nev'], 'alapitas': c['alapitas'], 'pont': round(top, 2),
                'ar': [[b[2]['nev'], int(b[2]['elso_ev']), int(b[2]['utolso_ev'])] for b in best if b[1] == 'ar'],
                'kib': [[b[2]['nev'], b[2]['alapitas'], b[2]['megszunes']] for b in best if b[1] == 'kib']})
json.dump(jel, open('/home/claude/fs/rt232/tm_jeloltek_232.json','w'), ensure_ascii=False, indent=0)
json.dump(canon, open(F,'w'), ensure_ascii=False)
print('Tőzsdemúzeum-jelölt', len(jel))
