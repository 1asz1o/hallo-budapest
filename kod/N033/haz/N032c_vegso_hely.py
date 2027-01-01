# N032c – a házjegyzéki tételek végső helye: elsődlegesen a legközelebbi telefonkönyv szerinti hely (N032b);
# kiegészítő hely (a jegyzék eddigi helye: 1926/1931 az 1933-as házból, 1933/1942 saját geokódolás) csak akkor,
#   (a) ha a telefonkönyv szerint nincs hely, vagy (b) ha a telefonkönyvi hely nem a nyomtatott utcán van, a régi viszont igen;
# a régi hely is kimarad, ha a kerület-ellenőrzésen elbukik, vagy (N033) a régi város területén kívül van
#   (régi város ≈ a mai I–III. és V–XIV. kerület, 100 m türéssel; lásd N032a csatolt()).
import pandas as pd, numpy as np, re, unicodedata, json
exec(open('/tmp/near.py').read())
fold=lambda s: unicodedata.normalize('NFKD',(s if isinstance(s,str) else '').lower()).encode('ascii','ignore').decode()
TIPSZO={'utca','utcza','ut','ter','korut','krt','u','rakpart','koz','sor','fasor','utja','tere'}
def stem(s):
    s=fold(s); s=re.sub(r'^\s*[ivxl]{1,5}\.\s*','',s); s=re.sub(r'[^a-z ]',' ',s)
    return ''.join(x for x in s.split() if x not in TIPSZO)[:5]
def illik(lon,lat,st):
    if not st or lon!=lon: return None
    for n,d in near(lon,lat,4):
        if d>60: break
        sn=stem(n)
        if sn[:5]==st[:5] or (len(st)>=4 and sn.startswith(st[:4])): return True
    return False
import json as _json
from shapely.geometry import shape as _shape, Point as _Point
from shapely.ops import transform as _tr, unary_union as _uu
from shapely.prepared import prep as _prep
from pyproj import Transformer as _T
_F=_T.from_crs(4326,23700,always_xy=True).transform
_VAROS=_prep(_tr(_F,_uu([_shape(f['geometry']) for f in _json.load(open('/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/keruletek_1950.json'))['features'] if f['properties']['kerulet'] in ('I','II','III','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV')])).buffer(100))
def varosban(la,lo): return la==la and _VAROS.contains(_Point(*_F(lo,la)))
O=pd.read_pickle('hazjegyzekek_uj_hely.pkl'); ST={}
_L=pd.read_csv('/home/claude/N024/N024_hazkapcsolas.csv',dtype=str)   # a legfrissebb kapcsolatkészlet (N016 → N022 → N024)
N16={y:_L[_L.ev==str(y)].set_index('haz_id').haz1933_N024 for y in (1926,1931,1942)}
for ev in (1933,1942,1926,1931):
    d=O[ev].copy(); st=d.utca.map(stem)
    if ev in (1926,1931):   # kiegészítő hely: a kapcsolt (N024) 1933-as ház VÉGSŐ (már telefonkönyv szerinti) helye
        h33=d.haz_id.map(N16[ev]); H=O[1933].drop_duplicates('haz_id').set_index('haz_id')
        d['haz1933_N016']=h33
        d['regi_lat']=h33.map(H.lat_v); d['regi_lon']=h33.map(H.lon_v)
        d['tav']=np.hypot((d.uj_lat-d.regi_lat)*111320,(d.uj_lon-d.regi_lon)*75300)
        d['regi_keruletben']=None
    m=(d.tav>=200)
    d['uj_illik']=None; d['regi_illik']=None
    d.loc[m,'uj_illik']=[illik(lo,la,s) for lo,la,s in zip(d.loc[m,'uj_lon'],d.loc[m,'uj_lat'],st[m])]
    d.loc[m,'regi_illik']=[illik(lo,la,s) for lo,la,s in zip(d.loc[m,'regi_lon'],d.loc[m,'regi_lat'],st[m])]
    uj_ok=d.uj_lat.notna() & ~((d.uj_illik==False)&(d.regi_illik==True))
    d['regi_varosban']=[varosban(la,lo) for la,lo in zip(d.regi_lat,d.regi_lon)]
    regi_ok=d.regi_lat.notna() & (d.regi_keruletben!=False) & d.regi_varosban
    d['lat_v']=np.where(uj_ok,d.uj_lat,np.where(regi_ok,d.regi_lat,np.nan))
    d['lon_v']=np.where(uj_ok,d.uj_lon,np.where(regi_ok,d.regi_lon,np.nan))
    d['hely_forras']=np.where(uj_ok,d.uj_modszer,np.where(regi_ok,'kiegészítő: a jegyzék eddigi helye',None))
    gp=d.get('geo_pontossag_N016',d.get('geo_pontossag'))
    d['pont_v']=np.where(uj_ok,d.uj_pont,np.where(regi_ok,gp if gp is not None else 'hazszam',None))
    s=dict(tetel=len(d),eddig=int(d.regi_lat.notna().sum()),most=int(d.lat_v.notna().sum()),
           telefonkonyv=int(uj_ok.sum()),kiegeszito=int((~uj_ok&regi_ok).sum()),kimarad_regi_rossz_keruletben=int((~uj_ok&d.regi_lat.notna()&(d.regi_keruletben==False)).sum()),kimarad_regi_varoson_kivul=int((~uj_ok&d.regi_lat.notna()&(d.regi_keruletben!=False)&~d.regi_varosban).sum()),
           regi_helyett_maradt=int((d.uj_lat.notna()&~uj_ok&regi_ok).sum()),athelyezve_200m=int((uj_ok&(d.tav>=200)).sum()))
    print(ev,s); ST[ev]=s; O[ev]=d
pd.to_pickle(O,'hazjegyzekek_vegso_hely.pkl'); json.dump(ST,open('N032_vegso_hely_stat.json','w'),ensure_ascii=False,indent=1)
