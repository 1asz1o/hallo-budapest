# N033 – az N031p változatlan logikával, a végleges (N033) pontokon és az N033m 1921-es helyeken
# N031p – a Cégek fül utcaszintű rétegei: data/racs/ceg<év>_utca.json (állapot) és data/racs/cegp_utca.json (évpárok)
# Cégkörök és mutatók: a 194/194c szerint (j = jogi formás, s = szaknévsori; n, su, lq, rt, ip; küszöbök: su/lq ≥ 10 előfizető, rt/ip ≥ 5 cég).
# Utcához rendelés: a H007 (haz42_utca) szerint – az 1929-es utcahálózat 60 m-en belüli, azonos nevű utcája, ennek híján a 25 m-en belüli legközelebbi.
# Bemenet: a pöttyök új (N031, áthelyezett) változata.
import json, re, unicodedata, collections, sys
from pyproj import Transformer
from shapely.geometry import shape, Point
from shapely.strtree import STRtree
UJ='/home/claude/N033/w/site/data/'; M='/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/'; KI='/home/claude/N033/w/site/data/racs/'
import os; os.makedirs(KI,exist_ok=True)
src=open('/mnt/user-data/uploads/AI_BP_TELEFON/03_kod/194/194_cegek_idosor.py').read().split('R = collections.defaultdict(list)')[0]
src=src.replace("S = '/home/claude/work/site/data/'","S = '"+UJ+"'")
g={}; exec(src,g); ujrekord=g['ujrekord']; fold=g['fold']
F=Transformer.from_crs(4326,23700,always_xy=True).transform
fz=lambda s: re.sub(r'[^a-z]','',fold(s))
U=json.load(open(M+'utcak_1929.json'))['features']
GE=[shape(f['geometry']) for f in U]
from shapely.ops import transform as stransform
GE=[stransform(F,x) for x in GE]; TREE=STRtree(GE)
NEVEK=[{fz(n)[:6] for n in [f['properties']['nev'],f['properties'].get('mai')]+(f['properties'].get('valtozatok') or []) if fz(n)} for f in U]
def utcanev(cim):
    c=re.sub(r'^\s*[IVXL]{1,5}\.\s*','',cim or ''); m=re.match(r'([^\d]+)',c)
    return m.group(1).strip(' ,.') if m else ''
_c={}
def SIDR(lon,lat,cim):
    if lon is None or lat is None: return -1
    k=(round(lon,6),round(lat,6),cim)
    if k in _c: return _c[k]
    p=Point(*F(lon,lat)); jel=[int(i) for i in TREE.query(p.buffer(60))]
    nv={fz(utcanev(cim))[:6]}-{''}
    d=sorted((GE[i].distance(p),i) for i in jel)
    s=next((i for dd,i in d if nv&NEVEK[i]),None)
    if s is None: s=int(d[0][1]) if d and d[0][0]<=25 else -1
    _c[k]=s; return s
EVEK=[1906,1917,1921,1929,1936,1941,1945,1946,1947,1948,1949,1950]
R=collections.defaultdict(list); T=collections.defaultdict(collections.Counter)
for ev in (1906,1917,1929,1936,1945,1946,1947,1948,1949,1950):
    d=json.load(open(UJ+f'elofizetok_{ev}.json')); Mz=d['mezok']; AG=d['agazatok']
    iN,iR,iA,iLo,iLa,iC=(Mz.index(x) for x in ('nev','rovatok','agazat','lon','lat','cim'))
    for t in d['tetelek']:
        s=SIDR(t[iLo],t[iLa],t[iC])
        if t[iLo] is not None: T[ev][s]+=1
        if not (t[iN] or '').strip(): continue
        rov=str(t[iR] or '')
        szak=(bool(rov) if ev==1929 else rov.startswith('szaknévsor')) if ev not in (1906,1945,1946,1950) else False
        a=AG[t[iA]] if isinstance(t[iA],int) and 0<=t[iA]<len(AG) else ''
        r=ujrekord(ev,t[iLo],t[iLa],t[iN],szak,a)
        if r['jogi'] or r['szak']: r['sid']=s; R[ev].append(r)
    print(ev,'előfizető',sum(T[ev].values()),'utcához',sum(v for k,v in T[ev].items() if k>=0),'cég',len(R[ev]))
c21=json.load(open(UJ+'cegek_1921.json'))
for t in c21['tetelek']:
    if t[0] is None or t[1] is None: continue
    tip=c21['tipusok'][t[3]] if isinstance(t[3],int) else t[3]
    r=ujrekord(1921,t[0],t[1],t[2],False,'',tipus=(tip!='egyeni')); r['rt']=tip in ('rt','kft'); r['sid']=SIDR(t[0],t[1],t[5]); R[1921].append(r)
c41=json.load(open(M+'cegek_1941.json'))
for t in c41['tetelek']:
    if t[0] is None or t[1] is None: continue
    r=ujrekord(1941,t[0],t[1],t[2],t[9]==0,t[4]); r['sid']=SIDR(t[0],t[1],t[6]); R[1941].append(r)
pct=lambda a,b: round(100*a/b,1)
VAROS={}
for ev in EVEK:
    tot=sum(T[ev].values()) if ev in T else 0
    for kor,fl in (('j','jogi'),('s','szak')):
        nf=sum(1 for r in R[ev] if r[fl] and r['lat'] is not None)
        VAROS[f'{ev}{kor}']=nf/tot if tot and nf else None
def tul(sid): P=U[sid]['properties']; return dict(sid=sid,nev=P['nev'],ker=P.get('ker'),mai=P.get('mai'))
STAT={}
PAR=collections.defaultdict(lambda:{'t':{},'j':{},'s':{}})
for ev in EVEK:
    C=collections.defaultdict(lambda:{'j':[],'s':[]})
    for r in R[ev]:
        if r['sid']<0: continue
        if r['jogi']: C[r['sid']]['j'].append(r)
        if r['szak']: C[r['sid']]['s'].append(r)
    feat=[]
    for sid,dd in C.items():
        p={}; tot=T[ev].get(sid,0) if ev in T else 0
        for kor in ('j','s'):
            L=dd[kor]
            if not L: continue
            p[kor+'n']=len(L); PAR[sid][kor][str(ev)]=len(L)
            if tot>=10:
                p[kor+'su']=pct(len(L),tot)
                if VAROS[f'{ev}{kor}']: p[kor+'lq']=round(len(L)/tot/VAROS[f'{ev}{kor}'],2)
            if len(L)>=5:
                p[kor+'rt']=pct(sum(r['rt'] for r in L),len(L))
                A=[r for r in L if r['agazat'] and r['agazat']!='Besorolatlan']
                if len(A)>=5: p[kor+'ip']=pct(sum(r['ipar'] for r in A),len(A))
        if not p: continue
        p['ossz']=tot; p['n']=max(p.get('jn',0),p.get('sn',0))
        feat.append({'type':'Feature','id':len(feat),'properties':dict(p,id=len(feat),m='utca',**tul(sid)),'geometry':U[sid]['geometry']})
    json.dump({'type':'FeatureCollection','meret':'utca','egyseg':'utca (1929-es utcahálózat)','ev':ev,'features':feat},open(KI+f'ceg{ev}_utca.json','w'),ensure_ascii=False,separators=(',',':'))
    STAT[ev]=dict(utca=len(feat),ceg_utcahoz=sum(r['sid']>=0 for r in R[ev]),ceg_osszes=len(R[ev]))
for ev in T:
    for sid,n in T[ev].items():
        if sid>=0 and sid in PAR: PAR[sid]['t'][str(ev)]=n
pf=[{'type':'Feature','id':k,'properties':dict(t=v['t'],j=v['j'],s=v['s'],**tul(sid)),'geometry':U[sid]['geometry']} for k,(sid,v) in enumerate(sorted(PAR.items()))]
json.dump({'type':'FeatureCollection','meret':'utca','evek':EVEK,'varos':VAROS,'features':pf},open(KI+'cegp_utca.json','w'),ensure_ascii=False,separators=(',',':'))
STAT['parok_utca']=len(pf); STAT['varos_cegarany']={k:round(100*v,2) for k,v in VAROS.items() if v}
json.dump(STAT,open('/home/claude/N033/N033_ceg_utca_stat.json','w'),ensure_ascii=False,indent=1); print(json.dumps(STAT,ensure_ascii=False)[:1500])
