# N033g – ágazat az új pontokra és a pótolt nevű pontokra
#  (1) csak az új és a pótolt nevű pontokra: foglalkozásból becsült ágazat (069 kulcsszavas besorolás; a 148-as bővített szótár nem maradt meg), ahogy a 196/076 a többi tételnél: t[6], t[7] = 'becsült: <kulcsszó>', t[11] foglalkozás-ágazat
#  (2) szaknévsoros években (1917, 1936, 1947, 1948, 1949) a szaknévsori tételek hívószám + névellenőrzés (≥60) szerinti kapcsolása az új pontokhoz (183b szabálya)
#  (3) 1929: az új pontok ágazata a 037-es v27 tábla szaknévsori ágazata (szak_fo_agazat), ha van
import json, re, csv, collections, unicodedata, pandas as pd
from rapidfuzz import fuzz
W='/home/claude/N033/w/site/data/'
K={}; exec(open('/home/claude/N033/w/w06/069_agazat_1906.py').read().split("T = json.load")[0],K); besorol=K['besorol']; SZOTAR=K['SZOTAR']; A=K['A']; fold69=K['fold']; SZEMELY=K['SZEMELY']
def besorol_fogl(nev):   # foglalkozás-ágazat: a lakás-szabály nélkül (148)
    f=fold69(SZEMELY.sub('',nev,count=1)) if SZEMELY.match(nev) else fold69(nev)
    best=None
    for a,rx in SZOTAR:
        m=rx.search(f)
        if m and (best is None or best[0]==A['Kereskedelem (vegyes, nagy-, bizományi)']):
            best=(a,m.group(0))
            if a!=A['Kereskedelem (vegyes, nagy-, bizományi)']: break
    return best[0] if best else -1
fold=lambda s: re.sub(r'[^a-z]','',unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode())
N=pd.read_csv('/home/claude/N033/N033_potty_athelyezes_naplo.csv',sep=';',dtype=str)
UJ={(int(e),i) for e,i,u in zip(N.ev,N.id,N.uj) if str(u) in ('1','1.0')}
NEVP=pd.read_pickle('/home/claude/N031/pontok/nevek_vegleges.pkl')
SZ={1917:'182_BPTEL_1917',1936:'183_BPTEL_1936',1947:'197_BPTEL_1947',1948:'184_BPTEL_1948',1949:'184_BPTEL_1949'}
v27=pd.read_csv('/mnt/user-data/uploads/AI_BP_TELEFON/07_szaknevsor/037_BPTEL_1929-05_tetelek_v27_agazattal.csv',sep=';',dtype=str,encoding='utf-8-sig',usecols=['id','szak_fo_agazat','szak_rovatok']).set_index('id')
M0='/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/'
ST={}
for ev in (1906,1917,1929,1936,1945,1946,1947,1948,1949,1950):
    S=json.load(open(W+f'elofizetok_{ev}.json')); AG=S['agazatok']; st=collections.Counter()
    uj=[t for t in S['tetelek'] if (ev,t[9]) in UJ]
    NEV0={t[9]:(t[2] or '').strip() for t in json.load(open(M0+f'elofizetok_{ev}.json'))['tetelek']}   # N031 előtti nevek: a pótolt nevű tételek felismeréséhez
    for t in S['tetelek']:
        becsult=(t[7] or '')=='' or (t[7] or '').startswith('becsült')
        potolt=(t[9] in NEV0 and not NEV0[t[9]] and (t[2] or '').strip() and ev!=1929)   # 1929: a nem szaknévsori tétel besorolatlan marad (a kötet szabálya)
        if (ev,t[9]) in UJ or (potolt and becsult and t[6]==-1):
            if ev==1929:
                x=v27.loc[t[9]] if t[9] in v27.index else None
                if x is not None and isinstance(x.szak_fo_agazat,str) and x.szak_fo_agazat in AG:
                    t[6]=AG.index(x.szak_fo_agazat); t[7]=(x.szak_rovatok or '')[:200]; st['szaknevsor_1929']+=1
                else:
                    t[6]=-1   # 1929: a szaknévsorhoz nem kapcsolt tétel besorolatlan (a kötet szabálya)
                t[11]=besorol_fogl(t[2] or '')
            else:
                a,kw=besorol(t[2] or ''); t[6]=a; t[7]=('becsült: '+kw) if a>=0 else ''; t[11]=besorol_fogl(t[2] or ''); st['becsult']+=int(a>=0)
            st['ujraszamolt']+=1
    if ev in SZ:
        TELRE=r'\d{3}-\d{3}' if ev>=1945 else r'\d-\d{3}-\d{2}'
        IDX=collections.defaultdict(list)
        for i,t in enumerate(S['tetelek']):
            if (ev,t[9]) in UJ:
                for x in re.findall(TELRE,t[5] or ''): IDX[x].append(i)
        hozza=collections.defaultdict(list)
        for e in csv.DictReader(open(f'/mnt/user-data/uploads/AI_BP_TELEFON/07_szaknevsor/{SZ[ev]}_szaknevsor_tetelek.csv',encoding='utf-8-sig'),delimiter=';'):
            for x in re.findall(TELRE,e.get('szamok') or ''):
                L=IDX.get(x)
                if L:
                    sc={i:fuzz.partial_ratio(fold(e.get('nev'))[:20],fold(S['tetelek'][i][2])[:40]) for i in L}; b=max(sc,key=sc.get)
                    if sc[b]>=60 or not fold(e.get('nev'))[:4]: hozza[b].append(e)
                    break
        for i,L in hozza.items():
            ags=collections.Counter(e['agazat'] for e in L if e.get('agazat') and e['agazat']!='Besorolatlan')
            if ev>=1945 and not ags: continue
            rv=sorted({(e.get('rovat_hatalyos') or e.get('rovat') or '') for e in L} - {''})
            S['tetelek'][i][7]=('szaknévsor: '+' · '.join(rv))[:200]
            if ags:
                a=ags.most_common(1)[0][0]
                if a not in AG: AG.append(a)
                S['tetelek'][i][6]=AG.index(a); st['szaknevsor_kapcsolt']+=1
    json.dump(S,open(W+f'elofizetok_{ev}.json','w'),ensure_ascii=False,separators=(',',':'))
    ST[ev]=dict(st,uj_pont=len(uj)); print(ev,ST[ev])
json.dump(ST,open('/home/claude/N033/N033g_agazat_stat.json','w'),ensure_ascii=False,indent=1)
