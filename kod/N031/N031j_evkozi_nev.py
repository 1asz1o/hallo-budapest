# N031j – név átvétele szomszédos kötetből: ugyanaz a hívószám ÉS ugyanaz a cím (utca + házszám). Visszatartásos próba a névvel bíró tételeken.
import pandas as pd, re, unicodedata, numpy as np
from difflib import SequenceMatcher
fold=lambda s: unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode().replace('cz','c')
A=pd.read_pickle('/home/claude/N016/out_a.pkl')
V=pd.read_pickle('/home/claude/N030/V_telefonkonyv_vegleges_hely.pkl')
A['mai_v']=V.mai_utca.values
A=A[A.ev>=1936].copy()
A['d']=A.tel.fillna('').astype(str).str.replace(r'\D','',regex=True)
A['hk']=pd.to_numeric(A.h,errors='coerce')
A['nev']=A.nev.fillna('').astype(str)
A['utk']=A.mai_v.fillna('').map(fold)
SOR=[1936,1945,1946,1947,1948,1949,1950]
STOP={'magyar','budapesti','orszagos','kir','lakasa','iroda','irodaja','uzlete','tarsa','rt','ozv','ifj'}
def szavak(s): return {w for w in re.findall(r'[a-z]{4,}',fold(s)) if w not in STOP}
def egyezik(a,b):
    A1,B1=szavak(a),szavak(b)
    return bool(A1) and bool(B1) and any(x==y or SequenceMatcher(None,x,y).ratio()>=0.85 for x in A1 for y in B1)
nevvel=A[A.nev.str.strip().str.len()>2]
IDX={}
for ev,d,u,h,n in zip(nevvel.ev,nevvel.d,nevvel.utk,nevvel.hk,nevvel.nev):
    if len(d)>=5 and u and h==h: IDX.setdefault((d,u,int(h)),[]).append((ev,n))
def javasol(ev,d,u,h):
    """a legközelebbi kötet(ek) neve ugyanazon számon és címen; csak ha egyértelmű"""
    if not(len(d)>=5 and u and h==h): return None,None
    L=[(abs(SOR.index(e)-SOR.index(ev)),e,n) for e,n in IDX.get((d,u,int(h)),[]) if e!=ev]
    if not L: return None,None
    m=min(x[0] for x in L); kozeli=[x for x in L if x[0]==m]
    # egyértelműség: a legközelebbi kötet(ek) nevei egymással egyezzenek
    if len(kozeli)>1 and not all(egyezik(kozeli[0][2],x[2]) for x in kozeli[1:]): return None,None
    return kozeli[0][2],kozeli[0][1]
if __name__=='__main__':
    B=nevvel.sample(20000,random_state=11)
    r=[]
    for ev,d,u,h,n in zip(B.ev,B.d,B.utk,B.hk,B.nev):
        j,e=javasol(ev,d,u,h)
        if j is not None: r.append((abs(SOR.index(e)-SOR.index(ev)),egyezik(n,j)))
    r=pd.DataFrame(r,columns=['lepes','ok'])
    print('próba',len(B),'javaslat',len(r),'helyes arány',round(r.ok.mean(),4))
    print(r.groupby('lepes').ok.agg(['size','mean']))
