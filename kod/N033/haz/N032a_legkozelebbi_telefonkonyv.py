# N032a – „legközelebbi telefonkönyv” geokódoló: egy korabeli cím (év, kerület, utca, házszám) helye
#  1. az időben legközelebbi telefonkönyvben azonos cím (kerület + utcakulcs + házszám) → annak a tételnek a végleges (N030) helye;
#  2. ugyanebben a kötetben az utca megvan → a kötet utcanév-feloldása (mai utca) + a mai címpont (házszám, ill. közeli házszám);
#  3. a következő legközelebbi kötet (1–2. lépés), és így tovább; csak ezután jönnek a kiegészítő helyek (konkordancia, más időszakhoz kötés).
import pandas as pd, numpy as np, collections, os, sys
_cwd=os.getcwd(); exec(open('/home/claude/N030/N030_setup.py').read()); os.chdir(_cwd)
def kulcs(s): return ukey(s)+'#'+tipus(s)
TK=[1906,1917,1929,1936,1945,1946,1947,1948,1949,1950]
A0=pd.read_pickle('/home/claude/N016/out_a.pkl')
V0=pd.read_pickle('/home/claude/N033/V_ellenorzott.pkl')   # N033: az ellenőrzött (N033b) telefonkönyvi helyek
A0['vlat']=V0.lat.values; A0['vlon']=V0.lon.values; A0['vmai']=V0.mai_utca.values; A0['vpont']=V0.pontossag.values; A0['vker']=V0.kerulet.values
A0['hk']=pd.to_numeric(A0.h,errors='coerce')
A0['kerx']=A0.vker.fillna(A0.ker).fillna('').astype(str)
CIM=collections.defaultdict(list); CIM_K=collections.defaultdict(list); UT=collections.defaultdict(collections.Counter); UT_K=collections.defaultdict(collections.Counter)
for ev,ker,kt,h,la,lo,mai,pont_ in zip(A0.ev,A0.kerx,A0.kt,A0.hk,A0.vlat,A0.vlon,A0.vmai,A0.vpont,):
    if not isinstance(kt,str) or kt.startswith('#'): continue
    if la==la and pont_ in ('hazszam','hazszam_kozeli') and h==h:
        CIM[(ev,ker,kt,int(h))].append((la,lo,pont_,mai)); CIM_K[(ev,kt,int(h))].append((la,lo,pont_,mai,ker))
    if isinstance(mai,str) and mai: UT[(ev,ker,kt)][mai]+=1; UT_K[(ev,kt)][mai]+=1
# OSM-címpontok utcánként (a kerülethelyes kereséshez)
O=pd.read_csv('/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/osm/budapest_cimpontok.tsv',sep='\t',dtype=str,usecols=lambda c:c in ('addr:street','addr:housenumber','@lat','@lon'))
O['hn']=pd.to_numeric(O['addr:housenumber'].str.extract(r'^(\d+)')[0],errors='coerce'); O['lat']=O['@lat'].astype(float); O['lon']=O['@lon'].astype(float)
O['tiszta']=O['addr:housenumber'].str.fullmatch(r'\d+').fillna(False)
OSM={k:g[['hn','lat','lon','tiszta']].reset_index(drop=True) for k,g in O.groupby('addr:street')}
# referenciapont: az adott kötet adott (kerület, utca) tételeinek mediánhelye
_R=collections.defaultdict(list); _RK=collections.defaultdict(list)
for ev,ker,kt,la,lo in zip(A0.ev,A0.kerx,A0.kt,A0.vlat,A0.vlon):
    if isinstance(kt,str) and la==la: _R[(ev,ker,kt)].append((la,lo)); _RK[(ev,kt)].append((la,lo))
def _ref(L,tures=1200):
    if not L: return None
    a=np.array(L); m=np.median(a,axis=0); d=np.hypot((a[:,0]-m[0])*111320,(a[:,1]-m[1])*75300)
    return (float(m[0]),float(m[1])) if np.percentile(d,80)<=tures else None
def hely_ref(mai,h,ref,R=1500):
    p=OSM.get(mai)
    if p is None or ref is None: return None
    p=p[np.hypot((p.lat-ref[0])*111320,(p.lon-ref[1])*75300)<R]
    if len(p)==0 or h is None: return None
    e=p[p.hn==h].sort_values('tiszta',ascending=False)
    if len(e): return float(e.lat.iloc[0]),float(e.lon.iloc[0]),'hazszam'
    q=p[(p.hn%2)==(h%2)]; q=q if len(q) else p
    j=(q.hn-h).abs().idxmin(); return float(q.at[j,'lat']),float(q.at[j,'lon']),'hazszam_kozeli'
def _egyezo(L,tures=60):
    """a jelöltek egy helyre esnek-e (tures m-en belül) → átlaguk, különben None"""
    if not L: return None
    la=np.array([x[0] for x in L]); lo=np.array([x[1] for x in L])
    d=np.hypot((la-np.median(la))*111320,(lo-np.median(lo))*75300)
    if d.max()>tures: return None
    return float(np.median(la)),float(np.median(lo)),('hazszam' if any(x[2]=='hazszam' for x in L) else 'hazszam_kozeli'),collections.Counter(x[3] for x in L).most_common(1)[0][0]
def _rendszer(ev): return 'regi' if ev<1930 else 'uj'
def sorrend(ev): return sorted(TK,key=lambda p:(abs(p-ev),p))
def jeloltek(ev,ker,utca,h,rsz=None):
    """a jelölt helyek a „legközelebbi telefonkönyv” sorrendjében: (lat, lon, pontosság, mai utca, módszer, kötet)"""
    kt=kulcs(utca or '')
    if kt.startswith('#') or len(kt)<3: return
    try: h=int(h)
    except: h=None
    ker=(ker or '').strip(); rsz=rsz or _rendszer(ev)
    for p in sorrend(ev):
        azonos=_rendszer(p)==rsz and ker
        if h is not None:
            L=CIM.get((p,ker,kt,h)) if azonos else None
            r=_egyezo(L) if L else None
            if r is None and not azonos: r=_egyezo(CIM_K.get((p,kt,h)))
            if r: yield r+(f'{p}-es telefonkönyv: azonos cím',p)
        C=UT.get((p,ker,kt)) if azonos else None
        if not C and not azonos:
            C=UT_K.get((p,kt))
            if C and len(C)>1 and C.most_common(1)[0][1]<0.8*sum(C.values()): C=None
        if C:
            mai=C.most_common(1)[0][0]
            ref=_ref(_R.get((p,ker,kt))) if azonos else _ref(_RK.get((p,kt)))
            r=hely_ref(mai,h,ref)
            if r: yield r+(mai,f'{p}-es telefonkönyv utcaneve ({mai}) + mai címpont',p)
# kerülethatárok (évenkénti térkép, 300 m türéssel)
import json as _json
from shapely.geometry import shape as _shape, Point as _Point
from shapely.ops import transform as _tr
from pyproj import Transformer as _T
_F=_T.from_crs(4326,23700,always_xy=True).transform
_KT={}
for _y in (1929,1936,1945):
    for f in _json.load(open(f'/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/keruletek_{_y}.json'))['features']:
        _KT[(_y,f['properties']['kerulet'])]=_tr(_F,_shape(f['geometry'])).buffer(300)
# kerület-ellenőrzés a telefonkönyvek saját pontjaiból: a hely 250 m-en belül van-e az adott kerületbeosztás azonos kerületű tételeihez
from scipy.spatial import cKDTree as _KD
_PX={'regi':[],'uj':[]}; _PK={'regi':[],'uj':[]}
for ev,ker,la,lo in zip(A0.ev,A0.kerx,A0.vlat,A0.vlon):
    if la==la and ker and ev<1950: _PX[_rendszer(ev)].append(_F(lo,la)); _PK[_rendszer(ev)].append(ker)
_KDT={k:(_KD(np.array(v)),np.array(_PK[k])) for k,v in _PX.items()}
def keruletben(ev,ker,lat,lon,R=250,rsz=None):
    """a hely környezetében (R m) a telefonkönyvi tételek legalább 30%-a ugyanabban a kerületben van-e (kevés szomszédnál: nem dönthető el)"""
    t,K=_KDT[rsz or _rendszer(ev)]
    ix=t.query_ball_point(_F(lon,lat),R)
    if len(ix)<5: return None
    return bool((K[ix]==(ker or '').strip()).mean()>=0.3)
exec(open('/home/claude/N031/N031_gyanus.py').read())
# N033: régi városi (I–XIV. kerületi) cím 1950 előtt csak a régi város területére eshet. Régi város ≈ a mai I–III. és V–XIV. kerület
#   (OSM-határok, 100 m türéssel); kívül esik a mai IV. (Újpest), a XV–XXII. (az 1950-ben csatolt települések) és Budapesten kívüli terület.
#   Azonos utcanév ott is van (pl. Kazinczy utca, Bajcsy-Zsilinszky út, Udvarhely utca, Bocskai utca). (Pesthidegkút a II., Békásmegyer a III. kerületen belül nem különül el.)
from shapely.ops import unary_union as _uu
from shapely.prepared import prep as _prep
_REGI_VAROS=('I','II','III','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV')
_VAROS=_prep(_tr(_F,_uu([_shape(f['geometry']) for f in _json.load(open('/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/keruletek_1950.json'))['features'] if f['properties']['kerulet'] in _REGI_VAROS])).buffer(100))
_VAROS50=_prep(_tr(_F,_uu([_shape(f['geometry']) for f in _json.load(open('/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/keruletek_1950.json'))['features'] if f['properties']['kerulet'] in _REGI_VAROS+('IV',)])).buffer(100))
def csatolt(lat,lon,ev=None):
    """a hely a (nyomtatott I–XIV. kerületi cím szerinti) városterületen kívül van-e; 1950-től az I–XIV. kerület a mai I–XIV. (IV. = Újpest)"""
    return not (_VAROS50 if ev and ev>=1950 else _VAROS).contains(_Point(*_F(lon,lat)))
def helyez(ev,ker,utca,h,cim=None,rsz=None,varos=None):
    """az első jelölt, amely a megadott kerületben van, utcatípusa nem ütközik a nyomtatott címmel,
    és (városi cím esetén) a régi város területére esik. N033: kerület nélküli címnél nincs kerület-ellenőrzés."""
    if varos is None: varos=bool((ker or '').strip())
    for r in jeloltek(ev,ker,utca,h,rsz):
        la,lo,pt,mai,mod,p=r
        if (ker or '').strip() and keruletben(ev,ker,la,lo,rsz=rsz) is False: continue
        if varos and csatolt(la,lo,ev): continue
        if gyanus(cim or utca,mai,9999,'N016'): continue
        return (la,lo,pt,mod,p)
    return None
