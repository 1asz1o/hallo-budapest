# 227 – részvénytársaságok kapcsolása: évek között, az 1906-os telefonkönyvhöz és az 1921-es Cégmutatóhoz
import json,re,unicodedata,collections
from rapidfuzz import fuzz, process
O=json.load(open('/home/claude/fs/rt/rt_1906_1909.json'))
AB={'keresk':'kereskedelmi','magy':'magyar','bpesti':'budapesti','bp':'budapest','gyár':'gyar','r.-t':'','rt':'','r. t':'','társ':'tarsasag','központi':'kozponti'}
def nrm(s):
    s=s.lower()
    s=re.sub(r'r\.\s*-?\s*t\.?|részvénytársaság|reszvenytarsasag|rt\.|\brt\b|társulat|társaság|tars\.?','',s)
    s=unicodedata.normalize('NFD',s); s=''.join(c for c in s if unicodedata.category(c)!='Mn')
    s=re.sub(r'[^a-z0-9 ]',' ',s); s=re.sub(r'\s+',' ',s).strip()
    return s
# kanonikus cégek az évek között
canon=[]; key={}
for y in ['1906','1907','1908','1909']:
    for no,r in O[y].items():
        n=nrm(r['nev'])
        if len(n)<4: continue
        best=None
        if canon:
            m=process.extractOne(n,[c['n'] for c in canon],scorer=fuzz.token_sort_ratio)
            if m and m[1]>=90 and y not in canon[m[2]]['ev'] and (abs(canon[m[2]]['alapitas']-r['alapitas'])<=1): best=m[2]
        if best is None:
            canon.append({'n':n,'nev':r['nev'],'alapitas':r['alapitas'],'csoport':r['csoport'],'ev':{}}); best=len(canon)-1
        canon[best]['ev'][y]={k:r.get(k) for k in ('no','toke','osztalek_pct','folyo_nyereseg','merleg_szerint')}
print('kanonikus cégek',len(canon),'mind a 4 évben',sum(len(c['ev'])==4 for c in canon))
# telefonkönyv 1906: cég jellegű tételek
T=json.load(open('/home/claude/fs/srv/data/elofizetok_1906.json'))
pers=lambda x: bool(re.match(r'^[A-ZÁÉÍÓÖŐÚÜŰ]{3,}[\s,]',x))
cand=[(i,nrm(t[2])) for i,t in enumerate(T['tetelek']) if not pers(t[2]) and re.search(r'(?i)r\.\s*-?\s*t|részv|bank|gyár|társ|egylet|intézet|takarék|biztosít|vasút|malom|nyomda',t[2])]
print('telefonkönyvi cégjelölt',len(cand))
CN=[c for _,c in cand]
for c in canon:
    m=process.extractOne(c['n'],CN,scorer=fuzz.token_set_ratio,score_cutoff=88)
    if m:
        # rövid, általános nevek ellen: legalább két egyező tartalmas szó
        common=set(c['n'].split())&set(m[0].split())
        if len([w for w in common if len(w)>3])>=2 and (fuzz.token_sort_ratio(c['n'],m[0])>=70 or m[0].startswith(c['n'])):
            t=T['tetelek'][cand[m[2]][0]]; c['tk1906']={'i':cand[m[2]][0],'nev':t[2][:120],'cim':t[4],'lon':t[0],'lat':t[1],'pont':m[1]}
print('telefonkönyvben 1906',sum('tk1906' in c for c in canon))
C=json.load(open('/home/claude/fs/srv/data/cegek_1921.json'))
CC=[nrm(t[2]) for t in C['tetelek']]
for c in canon:
    m=process.extractOne(c['n'],CC,scorer=fuzz.token_set_ratio,score_cutoff=90)
    if m:
        common=set(c['n'].split())&set(m[0].split())
        if len([w for w in common if len(w)>3])>=2 and (fuzz.token_sort_ratio(c['n'],m[0])>=80 or m[0].startswith(c['n'])):
            t=C['tetelek'][m[2]]; c['cm1921']={'id':t[8],'nev':t[2][:120],'cim':t[5],'lon':t[0],'lat':t[1],'pont':m[1]}
print('Cégmutatóban 1921',sum('cm1921' in c for c in canon))
json.dump(canon,open('/home/claude/fs/rt/rt_kanonikus.json','w'),ensure_ascii=False)
import random; random.seed(1)
s=[c for c in canon if 'tk1906' in c]; 
for c in random.sample(s,12): print(c['nev'][:40],'<->',c['tk1906']['nev'][:60],c['tk1906']['pont'])
s=[c for c in canon if 'cm1921' in c]
for c in random.sample(s,8): print(c['nev'][:40],'<->',c['cm1921']['nev'][:60])
