# 232 (a 229-es eljárás a kézi kanonikus táblán) – az 1906–1909-es budapesti részvénytársaságok továbbélése: 1917, 1921, 1929, 1936, 1941 és a közjegyzői cégsor (1920–1944)
import json, re, csv, unicodedata, collections
from rapidfuzz import fuzz, process
SRV='/home/claude/fs/srv/data/'
canon=json.load(open('/home/claude/fs/rt232/rt_kanonikus_232.json'))
fold=lambda s: unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode()
JOGI=re.compile(r'\b(r\.?\s?-?\s?t\.?|rt|reszvenytarsasag|kft|bt|kkt|tarsasag|tarsulat|szovetkezet|bank|takarekpenztar|biztosito|gyar|gyara|gyarak|vallalat|muvek|intezet|egyesulet|malom|nyomda|vasut|palya)\b')
STOP=set('es a az r t rt reszvenytarsasag tarsasag tarsulat budapesti budapest bp magyar elso cs kir kiralyi irodaja irodaja igazgatosaga osztalya mellek allomassal allomas'.split())
def nrm(s):
    s=fold(s); s=re.sub(r'\(\d+ mellek.*?\)','',s); s=re.sub(r'r\.\s*-?\s*t\.?|reszvenytarsasag|rt\.|\brt\b',' ',s)
    s=re.sub(r'[^a-z0-9 ]',' ',s); return re.sub(r'\s+',' ',s).strip()
def tart(n): return {w for w in n.split() if len(w)>3 and w not in STOP}
def forras_phone(ev):
    d=json.load(open(SRV+f'elofizetok_{ev}.json'))
    return [(nrm(t[2]),t) for t in d['tetelek'] if JOGI.search(fold(t[2]))]
SRC={}
for ev in (1917,1929,1936): SRC[str(ev)]=forras_phone(ev)
c21=json.load(open(SRV+'cegek_1921.json')); SRC['1921']=[(nrm(t[2]),t) for t in c21['tetelek'] if (c21['tipusok'][t[3]] if isinstance(t[3],int) else t[3])!='egyeni']
c41=json.load(open(SRV+'cegek_1941.json')); SRC['1941']=[(nrm(t[2]),t) for t in c41['tetelek']]
KJ=list(csv.DictReader(open('/mnt/user-data/outputs/AI_BP_TELEFON/10_halozat/179_kj_cegek_egyseges.csv',encoding='utf-8')))
SRC['kj']=[(nrm(r['egyseges_nev']),r) for r in KJ]
print({k:len(v) for k,v in SRC.items()})
def match(n,L):
    names=[x[0] for x in L]
    best=None
    for cand,sc,j in process.extract(n,names,scorer=fuzz.token_set_ratio,limit=5,score_cutoff=88):
        com=tart(n)&tart(cand)
        if len(com)<min(2,len(tart(n))) : continue
        so=fuzz.token_sort_ratio(n,cand)
        if so>=78 or cand.startswith(n) or n.startswith(cand):
            if best is None or so>best[1]: best=(j,so)
    return best
EVEK=['1917','1921','1929','1936','1941','kj']
for k,c in enumerate(canon):
    n=nrm(c['nev'])
    if len(tart(n))==0: c['tovabb']={}; continue
    tv={}
    for ev in EVEK:
        m=match(n,SRC[ev])
        if m:
            t=SRC[ev][m[0]][1]
            if ev=='kj': tv[ev]={'nev':t['egyseges_nev'],'elso':t['elso_ev'],'utolso':t['utolso_ev'],'pont':m[1]}
            else: tv[ev]={'nev':(t[2] or '')[:100],'pont':m[1]}
    c['tovabb']=tv
    if k%100==0: print('kész',k,'/',len(canon),flush=True)
json.dump(canon,open('/home/claude/fs/rt232/rt_kanonikus_232.json','w'),ensure_ascii=False)
print('megvan:',{ev:sum(ev in c['tovabb'] for c in canon) for ev in EVEK})
