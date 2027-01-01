# N031f – évközi ellenőrzés: ugyanazon a hívószámon más kötetben szereplő név egyezik-e a visszaállított névvel?
import pandas as pd, re, unicodedata, numpy as np
from difflib import SequenceMatcher
fold=lambda s: unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode().replace('cz','c')
A=pd.read_pickle('/home/claude/N016/out_a.pkl')
A=A[A.ev>=1936].copy()
A['d']=A.tel.fillna('').str.replace(r'\D','',regex=True)
A['nev']=A.nev.fillna('').astype(str)
STOP={'magyar','budapesti','orszagos','kir','dr','ozv','ifj','lakasa','iroda','irodaja','uzlete','es','tarsa','rt','r.-t'}
def szavak(s):
    return {w for w in re.findall(r'[a-z]{4,}',fold(s)) if w not in STOP}
def egyezik(a,b):
    A1,B1=szavak(a),szavak(b)
    if not A1 or not B1: return False
    return any(x==y or SequenceMatcher(None,x,y).ratio()>=0.85 for x in A1 for y in B1)
idx={}
for ev,d,n in zip(A.ev,A.d,A.nev):
    if len(d)>=5 and n.strip(): idx.setdefault(d,[]).append((ev,n))
def ellenoriz(ev,tel,nev):
    d=re.sub(r'\D','',tel or '')
    tobbi=[n for e,n in idx.get(d,[]) if e!=ev]
    if not tobbi or not nev: return None
    return any(egyezik(nev,n) for n in tobbi)
if __name__=='__main__':
    E=pd.read_pickle('pontok/nevtelen_jeloltek2.pkl')
    E['evkozi']=[ellenoriz(e,t,n) if isinstance(n,str) else None for e,t,n in zip(E.ev,E.szam,E.jelolt)]
    E['csop']=np.select([~E.nevszeru.astype(bool),E.betusorrend==True,E.betusorrend==False],['nem névszerű','betűrend jó','betűrend rossz'],'betűrend nem vizsgálható')
    a=E[E.kat.isin(['al_0','fo_0'])]
    print(a.groupby('csop').apply(lambda g: pd.Series({'n':len(g),'ellenorizheto':g.evkozi.notna().sum(),'egyezik':(g.evkozi==True).sum(),
        'arany':round((g.evkozi==True).sum()/max(1,g.evkozi.notna().sum()),3)})))
    # alapvonal: rendes főtételek a saját nevükkel
    B=A[(A.nev.str.len()>2)].sample(20000,random_state=7)
    r=[ellenoriz(e,t,n) for e,t,n in zip(B.ev,B.tel,B.nev)]
    r=pd.Series(r).dropna()
    print('alapvonal (rendes tételek):',len(r),'ellenőrizhető, egyezés',round(r.mean(),3))
    E.to_pickle('pontok/nevtelen_jeloltek3.pkl')
