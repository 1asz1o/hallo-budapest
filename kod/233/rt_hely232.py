# 232 – a kézi kanonikus táblán: hely az 1906-os telefonkönyvből és az 1921-es Cégmutatóból (a 227-es eljárással)
import json,re,unicodedata
from rapidfuzz import fuzz, process
def nrm(s):
    s=s.lower()
    s=re.sub(r'r\.\s*-?\s*t\.?|részvénytársaság|reszvenytarsasag|rt\.|\brt\b|társulat|társaság|tars\.?','',s)
    s=unicodedata.normalize('NFD',s); s=''.join(c for c in s if unicodedata.category(c)!='Mn')
    s=re.sub(r'[^a-z0-9 ]',' ',s); s=re.sub(r'\s+',' ',s).strip()
    return s
F='/home/claude/fs/rt232/rt_kanonikus_232.json'
canon=json.load(open(F))
for c in canon: c['n']=nrm(c['nev']); c.pop('tk1906',None); c.pop('cm1921',None)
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
json.dump(canon,open(F,'w'),ensure_ascii=False)
