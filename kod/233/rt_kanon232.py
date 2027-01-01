# 232 – kanonikus részvénytársaság-tábla a kézi átírásból (1906–1909)
import json, re, unicodedata
from rapidfuzz import fuzz, process
K = '/home/claude/fs/rt/kezi/'
AG = ['Pénzintézet','Egyéb ipar','Bánya, petróleum','Közlekedés','Malom-, sör-, cukor-, élelmiszeripar','Vas-, gép-, villamossági ipar','Építőipar','Kereskedelem, vegyes','Biztosító','Nyomdaipar']
P,E,B,Ko,M,V,Ep,Ke,Bi,N = range(10)
RANGES = {
 '1908': [(1,75,P),(76,83,Bi),(84,102,Ko),(103,165,M),(166,190,V),(191,229,B),(230,254,Ep),(255,270,N),(271,284,V),(285,376,E),(377,460,Ke)],
 '1909': [(1,75,P),(76,84,Bi),(85,103,Ko),(104,169,M),(170,196,V),(197,241,B),(242,268,Ep),(269,284,N),(285,300,V),(301,404,E),(405,490,Ke)],
}
fold = lambda s: unicodedata.normalize('NFKD', (s or '').lower()).encode('ascii','ignore').decode()
def nrm(s):
    s = fold(s); s = re.sub(r'r\.\s*-?\s*t\.?|reszvenytarsasag|\brt\b|tarsasag|tarsulat', ' ', s)
    return re.sub(r'\s+',' ', re.sub(r'[^a-z0-9 ]',' ', s)).strip()
def num(x):
    if x in (None,''): return None
    try: return int(x)
    except ValueError: return float(x)
Y = {y: json.load(open(K+f'kezi_{y}.json')) for y in ['1906','1907','1908','1909']}
for y in ('1908','1909'):
    for r in Y[y]:
        n = int(r['no']); r['ag'] = next(a for lo,hi,a in RANGES[y] if lo<=n<=hi)
canon = []
def add(y, r, j):
    rec = {k: num(r.get(k)) for k in ('no','db','befiz','toke','oszt_k','oszt_pct','osztalek','athozat','folyo','merleg')}
    if j is None:
        canon.append({'nev': r['nev'], 'n': nrm(r['nev']), 'alapitas': num(r['alapitas']), 'ag': r.get('ag'), 'ev': {}, 'nevek': {}}); j = len(canon)-1
    c = canon[j]; c['ev'][y] = rec; c['nevek'][y] = r['nev']
    if c['ag'] is None and r.get('ag') is not None: c['ag'] = r['ag']
    return j
# 1909 → 1906 visszafelé, hogy a szektor a 1908/09-es évekből öröklődjön
for y in ['1909','1908','1907','1906']:
    names = [c['n'] for c in canon]
    used = set()
    rows = sorted(Y[y], key=lambda r: int(r['no']))
    for r in rows:
        n = nrm(r['nev']); a = num(r['alapitas']); j = None
        if names:
            for cand, sc, i in process.extract(n, names, scorer=fuzz.token_sort_ratio, limit=5, score_cutoff=86):
                c = canon[i]
                if y in c['ev'] or i in used: continue
                if a is not None and c['alapitas'] is not None and abs(a - c['alapitas']) > 1: continue
                j = i; break
        used.add(add(y, r, j) if j is not None else add(y, r, None))
# szektor 1906/07-only cégeknek: a közvetlen szomszédoktól (a tábla ágazatonként, azon belül alapítás szerint rendezett)
for y in ['1907','1906']:
    rows = sorted(Y[y], key=lambda r: int(r['no']))
    idx = {}
    for j, c in enumerate(canon):
        if y in c['ev']: idx[c['ev'][y]['no']] = j
    seq = [canon[idx[int(r['no'])]]['ag'] for r in rows]
    for i, a in enumerate(seq):
        if a is None:
            prv = next((seq[k] for k in range(i-1,-1,-1) if seq[k] is not None), None)
            nxt = next((seq[k] for k in range(i+1,len(seq)) if seq[k] is not None), None)
            c = canon[idx[int(rows[i]['no'])]]
            c['ag'] = prv if prv == nxt or nxt is None else prv
            c['ag_bizonytalan'] = prv != nxt
            seq[i] = c['ag']
for c in canon:
    ly = max(c['ev']); c['nev'] = c['nevek'][ly]; c['n'] = nrm(c['nev'])
    t = [v['toke'] for v in c['ev'].values() if v.get('toke')]
    c['toke_max'] = max(t) if t else None
json.dump(canon, open('/home/claude/fs/rt232/rt_kanonikus_232.json','w'), ensure_ascii=False)
import collections
print('kanonikus cégek', len(canon), 'évek szerint', collections.Counter(len(c['ev']) for c in canon))
print('ágazat', collections.Counter(AG[c['ag']] for c in canon))
print('bizonytalan ágazat', [(c['nev'], list(c['ev'])) for c in canon if c.get('ag_bizonytalan')])
# kézi összevonások (névváltozat / névváltozás; a Hazai Hírlapnál és a Consumnál a forrás lábjegyzete igazolja)
MERGE = [('Sárospataki kovamalomkő gyár egylet','Sárospataki kovamalomkő r.-t.'),('Országos gazdasági bank','Gazdasági bank'),
         ('Révai Oszkár fűtőkészülék és fémárúgyár','Révai Oszkár fűtőkészülék gyár'),('„Vinea" magyar borterm.','„Vinea" magyar borkeresk.'),
         ('Hazai Hirlap kiadó','Magyar Hirlap kiadó'),('Consum kereskedelmi','pinczérek')]
def find(s): 
    r = [i for i,c in enumerate(canon) if c and (s.lower() in c['nev'].lower() or any(s.lower() in v.lower() for v in c['nevek'].values()))]
    return r
for a, b in MERGE:
    ia = [i for i in find(a)]; ib = [i for i in find(b) if i not in ia]
    assert len(ia)==1 and len(ib)==1, (a, b, ia, ib, [canon[i]['nev'] for i in ia+ib])
    A, Bc = canon[ia[0]], canon[ib[0]]
    assert not set(A['ev']) & set(Bc['ev']), (a, b)
    A['ev'].update(Bc['ev']); A['nevek'].update(Bc['nevek']); A['osszevonva'] = True
    canon[ib[0]] = None
canon = [c for c in canon if c]
# Lechner rákosi téglagyár: az alapítási év a forrásban 1906–1908: 1895, 1909: 1893 – egy társaság
L = [i for i,c in enumerate(canon) if 'lechner rákosi' in c['nev'].lower()]
assert len(L) == 2, L
A, Bc = canon[L[0]], canon[L[1]]; assert not set(A['ev']) & set(Bc['ev'])
A['ev'].update(Bc['ev']); A['nevek'].update(Bc['nevek']); A['osszevonva'] = True; A['alapitas_valtozat'] = sorted({A['alapitas'], Bc['alapitas']})
canon[L[1]] = None; canon = [c for c in canon if c]
for c in canon:
    if 'alagút' in c['nev'] or 'szállitmányozási' in c['nev'].lower() and 'Nemzetközi' in c['nev']: c['ag'] = Ko
    ly = max(c['ev']); c['nev'] = c['nevek'][ly]; c['n'] = nrm(c['nev'])
    t = [v['toke'] for v in c['ev'].values() if v.get('toke')]; c['toke_max'] = max(t) if t else None
    c['ev'] = dict(sorted(c['ev'].items()))
json.dump(canon, open('/home/claude/fs/rt232/rt_kanonikus_232.json','w'), ensure_ascii=False)
print('összevonás után', len(canon), collections.Counter(len(c['ev']) for c in canon), 'sorok', sum(len(c['ev']) for c in canon))
