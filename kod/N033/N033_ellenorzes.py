# N033 – helyellenőrzés: kerület (ugyanazon kötet N031 előtti pontjai) + utca (60 m-en belüli egyező vagy igazoltan átnevezett utca)
import numpy as np, re, unicodedata, pandas as pd
from scipy.spatial import cKDTree
from pyproj import Transformer
import json as _json
_SEG=np.load('/tmp/segs.npy'); _SEGN=_json.load(open('/tmp/segn.json'))
def near(lon,lat,k=5):
    x1,y1,x2,y2=_SEG[:,0],_SEG[:,1],_SEG[:,2],_SEG[:,3]
    cx=np.cos(np.radians(47.5)); px,py=(lon-x1)*cx,(lat-y1); dx,dy=(x2-x1)*cx,(y2-y1)
    L=dx*dx+dy*dy+1e-18; t=np.clip((px*dx+py*dy)/L,0,1); d=np.hypot(px-t*dx,py-t*dy)*111000
    o=np.argsort(d); out=[]; seen=set()
    for i in o:
        n=_SEGN[i]
        if n in seen: continue
        seen.add(n); out.append((n,int(d[i])))
        if len(out)==k: break
    return out
_T=Transformer.from_crs(4326,23700,always_xy=True).transform
_fold=lambda s: unicodedata.normalize('NFKD',(s if isinstance(s,str) else '').lower()).encode('ascii','ignore').decode().replace('cz','c')
_TIP={'utca','utcza','uteza','ulcza','ntcza','utea','uica','ut','ter','tere','korut','krt','u','rakpart','rkp','koz','sor','fasor','utja','setany','lejto','lepcso','dulo','telep','park','liget'}
def stem(s):
    s=_fold(s); s=re.sub(r'^\s*[ivxl]{1,5}\.\s*','',s); s=re.sub(r'\d.*$','',s); s=re.sub(r'[^a-z ]',' ',s)
    return ''.join(x for x in s.split() if x not in _TIP)[:8]
# igazolt átnevezések: N014 (adatvezérelt, módszerrel) + N025 szótár hiteles / kézzel ellenőrzött / kapcsolással javított sorai
RENAME=set()
_k=pd.read_csv('/home/claude/N014/N014_atnevezes_konkordancia.csv',sep=';',dtype=str)
for a,b in zip(_k.korabeli_alak,_k.mai_utca): RENAME.add((stem(a)[:5],stem(b)[:5]))
_s=pd.read_csv('/home/claude/N025/N025_utcanev_szotar_konkordancia.csv',dtype=str)
_s=_s[_s.allapot.isin(['hiteles alak','kézzel ellenőrizve','kapcsolással javítva'])]
for a,b in zip(_s.egyseges_alak,_s.mai_utca):
    if isinstance(b,str): RENAME.add((stem(a)[:5],stem(b)[:5]))
_KD={}
_KER=re.compile(r'^\s*([IVXL]{1,5})\.')
def kd_epit(ev,S,ix):
    P=[];K=[]
    for t in S['tetelek']:
        m=_KER.match(t[ix['cim']] or '')
        if m and t[ix['lon']] is not None: P.append(_T(t[ix['lon']],t[ix['lat']])); K.append(m.group(1))
    _KD[ev]=(cKDTree(np.array(P)),np.array(K))
def ker_ok(ev,cim,lon,lat,R=250):
    m=_KER.match(cim or '')
    if not m: return None
    t,K=_KD[ev]; ix=t.query_ball_point(_T(lon,lat),R)
    if len(ix)<5: return None
    return bool((K[ix]==m.group(1)).mean()>=0.3)
def utca_ok(cim,mai,lon,lat):
    st=stem(cim); sm=stem(mai) if isinstance(mai,str) else ''
    if len(st)<3: return None
    elf=[st]
    if sm and sm[:5]!=st[:5] and (st[:5],sm[:5]) in RENAME: elf.append(sm)
    for n,d in near(lon,lat,5):
        if d>60: break
        sn=stem(n)
        for s in elf:
            if sn[:5]==s[:5] or (len(s)>=4 and sn.startswith(s[:4])): return True
    return False
def _ok(ev,cim,mai,p):
    k=ker_ok(ev,cim,p[0],p[1]); u=utca_ok(cim,mai,p[0],p[1])
    return (k is not False) and (u is not False), k, u
def dontes_mozgat(ev,cim,mai,regi,uj):
    nok,nk,nu=_ok(ev,cim,mai,uj); rok,rk,ru=_ok(ev,cim,mai,regi)
    return dict(mozgat=bool(nok), uj_kerulet=nk, uj_utca=nu, regi_kerulet=rk, regi_utca=ru, regi_jo=bool(rok))
def dontes_uj(ev,cim,mai,p):
    ok,k,u=_ok(ev,cim,mai,p)
    return dict(mozgat=bool(ok), uj_kerulet=k, uj_utca=u, regi_kerulet=None, regi_utca=None, regi_jo=None)
