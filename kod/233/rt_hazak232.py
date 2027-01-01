# 232 (a 229-es eljárás a kézi kanonikus táblán) – az 1906–1909-es részvénytársaságok házai az 1926-os és az 1933-as házjegyzékben (csak cég típusú tulajdonosok)
import json, re, unicodedata, collections
import pandas as pd
from rapidfuzz import fuzz, process
B = '/mnt/user-data/outputs/AI_BP_TELEFON/12_ingatlan_cimtar/'
canon = json.load(open('/home/claude/fs/rt232/rt_kanonikus_232.json'))
for c in canon: c.pop('hazak', None)
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
STOP = set('es a az r t rt reszvenytarsasag tarsasag budapesti budapest magyar elso czeg ceg'.split())
def nrm(s):
    s = fold(s); s = re.sub(r'\(.*?\)', ' ', s); s = re.sub(r'r\.\s*-?\s*t\.?|reszvenytarsasag|reszv\.?\s*tars\.?|\brt\b', ' ', s)
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', s)).strip()
GEN = set('vallalat vallalata gyar gyara gyarak gyari egyesult altalanos hazai bpesti magy kozponti uzem uzemei telep'.split())
CN = [nrm(c['nev']) for c in canon]
def kot(nev):
    n = nrm(nev); nw = n.split()
    if not [w for w in nw if len(w) > 3 and w not in STOP]: return None
    for cand, sc, j in process.extract(n, CN, scorer=fuzz.token_set_ratio, score_cutoff=88, limit=5):
        cw = [w for w in cand.split() if len(w) > 3 and w not in STOP]
        if not cw: continue
        if not all(any(fuzz.ratio(w, x) >= 85 for x in nw) for w in cw) or fuzz.token_sort_ratio(n, cand) < 70: continue
        # fordított próba: a jegyzékbeli név megkülönböztető szavai is legyenek meg a társaság nevében (pl. „Pesti” ≠)
        dn = [w for w in nw if len(w) > 3 and w not in STOP and w not in GEN]
        if all(any(fuzz.ratio(w, x) >= 80 for x in cand.split()) for w in dn): return j
    return None
h26 = pd.read_csv(B + '177_haztulajdonosok_1926.csv', sep=';', dtype=str)
h33 = pd.read_csv(B + '048_haztulajdonosok_1933.csv', sep=';', dtype=str, encoding='utf-8-sig')
EREDM = {}
for ev, h in (('1926', h26), ('1933', h33)):
    c = h[(h.tulajdonos_tipus == 'ceg') & h.tulajdonos_nev.notna()]
    cache = {}
    for _, r in c.iterrows():
        nv = r.tulajdonos_nev
        if nv not in cache: cache[nv] = kot(nv)
        k = cache[nv]
        if k is None: continue
        d = EREDM.setdefault(k, {}).setdefault(ev, {'n': 0, 'ker': collections.Counter(), 'nevek': set(), 'pontok': []})
        d['n'] += 1; d['ker'][r.kerulet] += 1; d['nevek'].add(nv)
        try: d['pontok'].append([round(float(r.lon), 5), round(float(r.lat), 5)])
        except (TypeError, ValueError): pass
    print(ev, 'cégtulajdon', len(c), 'rt-hez kötött ház', sum(v[ev]['n'] for v in EREDM.values() if ev in v), 'társaság', sum(ev in v for v in EREDM.values()), flush=True)
for k, v in EREDM.items():
    canon[k]['hazak'] = {ev: {'n': d['n'], 'ker': dict(d['ker']), 'nev_a_jegyzekben': sorted(d['nevek'])[:3], 'pontok': d['pontok']} for ev, d in v.items()}
json.dump(canon, open('/home/claude/fs/rt232/rt_kanonikus_232.json', 'w'), ensure_ascii=False)
top = sorted(EREDM.items(), key=lambda x: -sum(d['n'] for d in x[1].values()))[:15]
for k, v in top: print(canon[k]['nev'][:45], {ev: d['n'] for ev, d in v.items()}, '|', '; '.join(sorted(set().union(*[d['nevek'] for d in v.values()])))[:90])
