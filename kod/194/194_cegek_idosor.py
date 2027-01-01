# 194 – cégidősor: cégtételek évenként (1906–1950 telefonkönyvek, Cégmutató 1921, cégtelefonkönyv 1941), két cégkörrel
#   jogi  = jogi formára utaló név (rt., kft., bt., kkt., „és társa”, szövetkezet, bank, takarékpénztár, biztosító, gyár, vállalat); 1921: a Cégmutató társas cégei
#   szak  = a szaknévsorhoz kapcsolt tétel (1917, 1929, 1936, 1941, 1948, 1949); 1906, 1921 és 1950: nincs
# cégkulcs: a név jogi formák, írásjelek és töltelékszavak nélküli első három jelentős szava (ékezet nélkül); évek közötti kapcsolás: azonos kulcs, ennek hiányában
# az első betűhármas szerinti csoportban token_sort_ratio ≥ 92
import json, re, unicodedata, collections, sys
from rapidfuzz import fuzz, process
S = '/home/claude/work/site/data/'
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii', 'ignore').decode()
JOGI = re.compile(r'\b(r\.?\s?-?\s?t\.?|rt|reszvenytarsasag|kft|k\.\s?f\.\s?t\.?|bt|kkt|es\s+t(ar)?s(a|ai)?|tsa|tarsa|tarsai|testverek|szovetkezet|szov\.|bank|takarekpenztar|biztosito|gyar|gyara|gyarak|vallalat|vallalata|ipartelep|muvek|nagykereskedes)\b')
RT = re.compile(r'\b(r\.?\s?-?\s?t\.?|rt|reszvenytarsasag|kft|k\.\s?f\.\s?t\.?)\b')
TOLT = set('es a az the und de der die das cs kir magyar budapesti budapest bp rt kft bt kkt tarsa tarsai tsa testverek szovetkezet szov ceg cege dr ozv ifj id'.split())
def kulcs(n):
    s = fold(n); s = re.sub(r'\(.*?\)', ' ', s); s = RT.sub(' ', s); s = re.sub(r'[^a-z ]', ' ', s)
    w = [x for x in s.split() if len(x) > 1 and x not in TOLT]
    return ' '.join(w[:3])
AG29 = json.load(open(S + 'elofizetok_1929.json'))['agazatok']
IPAR = {AG29[i] for i in (1, 7, 8, 10, 12, 18)}
def ujrekord(ev, lon, lat, nev, szak, agazat, tipus=None):
    f = fold(nev)
    jogi = bool(JOGI.search(f)) if tipus is None else tipus
    return dict(ev=ev, lon=lon, lat=lat, nev=nev, k=kulcs(nev), jogi=jogi, rt=bool(RT.search(f)), szak=szak, ipar=agazat in IPAR, agazat=agazat)
R = collections.defaultdict(list); OSSZ = collections.defaultdict(list)   # OSSZ: minden előfizető (a cégsűrűséghez)
for ev in (1906, 1917, 1929, 1936, 1945, 1946, 1947, 1948, 1949, 1950):   # 196: +1945–47
    d = json.load(open(S + f'elofizetok_{ev}.json')); M = d['mezok']; AG = d['agazatok']
    iN, iR, iA, iLo, iLa = (M.index(x) for x in ('nev', 'rovatok', 'agazat', 'lon', 'lat'))
    for t in d['tetelek']:
        OSSZ[ev].append((t[iLo], t[iLa]))
        if not (t[iN] or '').strip(): continue
        rov = str(t[iR] or '')
        szak = (bool(rov) if ev == 1929 else rov.startswith('szaknévsor')) if ev not in (1906, 1945, 1946, 1950) else False   # 197: 1947 szaknévsoros
        a = AG[t[iA]] if isinstance(t[iA], int) and t[iA] < len(AG) else ''
        r = ujrekord(ev, t[iLo], t[iLa], t[iN], szak, a)
        if r['jogi'] or r['szak']: R[ev].append(r)
c21 = json.load(open(S + 'cegek_1921.json'))
for t in c21['tetelek']:
    if t[0] is None or t[1] is None: continue
    tip = c21['tipusok'][t[3]] if isinstance(t[3], int) else t[3]
    R[1921].append(ujrekord(1921, t[0], t[1], t[2], False, '', tipus=(tip != 'egyeni')))
    R[1921][-1]['rt'] = tip in ('rt', 'kft')
c41 = json.load(open(S + 'cegek_1941.json'))
for t in c41['tetelek']:
    R[1941].append(ujrekord(1941, t[0], t[1], t[2], t[9] == 0, t[4]))
for ev in R:
    for i, r in enumerate(R[ev]): r['i'] = i
json.dump({str(k): v for k, v in R.items()}, open('/home/claude/work/ceg/cegek_evenkent.json', 'w'), ensure_ascii=False)
json.dump({str(k): v for k, v in OSSZ.items()}, open('/home/claude/work/ceg/osszes_elofizeto.json', 'w'))
# évek közti kapcsolás
PAROK = [(1906, 1917), (1917, 1929), (1921, 1929), (1929, 1936), (1936, 1941), (1936, 1948), (1948, 1950)]
def szavak(n):
    s = fold(n); s = re.sub(r'\(.*?\)', ' ', s); s = RT.sub(' ', s); s = re.sub(r'[^a-z ]', ' ', s)
    return [x for x in s.split() if len(x) > 1 and x not in TOLT][:4]
def kapcsol(A, B):
    # első jelentős szó (≥ 4 betű) szerinti csoport, abban a 4 első szó token_set_ratio ≥ 85 és az első szó hasonlósága ≥ 88 (OCR-hibatűrés)
    buck = collections.defaultdict(list)
    for r in B:
        w = szavak(r['nev'])
        if w and len(w[0]) >= 4: buck[w[0][:3]].append((w, r['i']))
    out = {}
    for r in A:
        w = szavak(r['nev'])
        if not w or len(w[0]) < 4 or len(w) < 2: continue
        hits = [i for (v, i) in buck.get(w[0][:3], ()) if fuzz.ratio(w[0], v[0]) >= 88 and fuzz.token_set_ratio(' '.join(w), ' '.join(v)) >= 85]
        if hits: out[r['i']] = hits
    return out
L = {}
for a, b in PAROK:
    m = kapcsol(R[a], R[b]); L[f'{a}_{b}'] = {str(k): v for k, v in m.items()}
    for kor in ('jogi', 'szak'):
        A = [r for r in R[a] if r[kor]]
        if not A: continue
        Bk = {r['i'] for r in R[b] if r[kor]}
        hit = sum(1 for r in A if any(j in Bk for j in m.get(r['i'], [])))
        print(a, b, kor, len(A), 'megmaradt', hit, round(hit / len(A), 3))
json.dump(L, open('/home/claude/work/ceg/kapcsolas.json', 'w'))
for ev in sorted(R): print(ev, 'jogi', sum(r['jogi'] for r in R[ev]), 'szak', sum(r['szak'] for r in R[ev]))
