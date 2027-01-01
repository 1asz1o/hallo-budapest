# N033r – Régi városi kerületű tételek a városterületen kívül: az 1950-ben csatolt településeken vagy Budapesten kívül (helyhiba javítása)
# Lelet: azonos utcanév a régi városban és egy 1950-ben csatolt településen is van (pl. Kazinczy utca: VII. és Újpest/Rákospalota;
#   Bajcsy-Zsilinszky út: V–VI. és Csepel; Rákosi út, Udvarhely utca, Bartók Béla út). A geokódolás több tételt a rossz,
#   akkor még nem budapesti utcára tett. Egy nyomtatott I–XIV. kerületi cím 1950 előtt (és 1950-ben is) nem eshet ezekre a településekre.
# Szabály: a tétel nyomtatott kerülete I–XIV., helye pedig a régi város területén kívül van → hibás hely. Régi város ≈ a mai I–III. és V–XIV.
#   kerület (OSM-határok, 100 m türéssel); kívül esik a mai IV. (Újpest), a XV–XXII. (1950-ben csatolt települések) és Budapesten kívüli terület.
#   Az 1950-es kötetben (Nagy-Budapest kerületbeosztása) az I–XIV. a mai I–XIV. kerület. Pesthidegkút (II.) és Békásmegyer (III.) nem különül el.
# Javítás, sorrendben: (1) a legközelebbi telefonkönyv szerinti hely (N032a helyez(), a városterület feltételével);
#   (2) ugyanannak a mai utcanévnek a régi városi címpontjai közül a házszám szerinti (azonos, ill. azonos paritású, legfeljebb 10 házszámnyira
#   levő) pont, ha a kerület-ellenőrzésen nem bukik el, és a jelöltek egy helyre esnek (60 m); (3) ugyanez a nyomtatott utcanév igazolt mai nevével.
#   Ha több régi városi utca jöhet szóba (más-más helyen), a kerület-ellenőrzésen átmenő marad; ha így sem egyértelmű, vagy nincs jelölt,
#   a pont lekerül a térképről (helye nem állapítható meg megbízhatóan).
# A honlapi pontfájlokat (w/site/data/elofizetok_Y.json) írja; napló: N033r_bekebelezett_naplo.csv, stat: N033r_stat.json
import os, re, json, collections, numpy as np, pandas as pd
from shapely.geometry import shape, Point
from shapely.ops import unary_union, transform
from shapely.prepared import prep
from pyproj import Transformer
os.chdir('/home/claude/N033/haz'); exec(open('N032a_legkozelebbi_telefonkonyv.py').read())
W='/home/claude/N033/w/site/data/'
F=Transformer.from_crs(4326,23700,always_xy=True).transform
ROMS=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV']
KR=re.compile(r'^\s*(XIV|XIII|XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I)\.\s*(.*)$')
# mai utcanév tételenként: a V (N033n) sora a pont helye + cím szerint
Vv=pd.read_pickle('/home/claude/N033/V_ellenorzott.pkl'); Aa=pd.read_pickle('/home/claude/N016/out_a.pkl')
MAI={}
for ev,lo,la,cim,mai,h in zip(Vv.ev,Vv.lon,Vv.lat,Aa.cim,Vv.mai_utca,Aa.h):
    if la==la and isinstance(mai,str): MAI[(ev,round(lo,5),round(la,5))]=(mai,h)
# régi városi OSM-címpontok utcánként
OV={}
for k,g in O.groupby('addr:street'):
    g=g[[not csatolt(la,lo) for lo,la in zip(g.lon,g.lat)]]
    if len(g): OV[k]=g[['hn','lat','lon','tiszta']].reset_index(drop=True)
OV50={}
for k,g in O.groupby('addr:street'):
    g=g[[not csatolt(la,lo,1950) for lo,la in zip(g.lon,g.lat)]]
    if len(g): OV50[k]=g[['hn','lat','lon','tiszta']].reset_index(drop=True)
def ujhely(ev,ker,mai,h):
    p=OV.get(mai) if ev<1950 else OV50.get(mai)
    if p is None or h is None: return None,'nincs régi városi címpont'
    e=p[p.hn==h]; pt='hazszam'
    if not len(e):
        q=p[(p.hn%2)==(h%2)&((p.hn-h).abs()<=10)]
        if not len(q): return None,'nincs közeli házszám'
        m=(q.hn-h).abs().min(); e=q[(q.hn-h).abs()==m]; pt='hazszam_kozeli'
    L=[(float(a),float(b)) for a,b in zip(e.lat,e.lon)]
    kk=[keruletben(ev,ker,a,b) for a,b in L]
    L2=[x for x,k in zip(L,kk) if k is True] or [x for x,k in zip(L,kk) if k is None]
    if not L2: return None,'a jelölt a kerület-ellenőrzésen elbukik'
    a=np.array(L2); m=np.median(a,axis=0)
    if np.hypot((a[:,0]-m[0])*111320,(a[:,1]-m[1])*75300).max()>60: return None,'több régi városi utca, nem egyértelmű'
    return (float(m[0]),float(m[1]),pt),'áthelyezve'
# ha a tétel mai utcaneve a régi városban ma nem létezik (a régi városi utcát azóta átnevezték), a nyomtatott utcanév igazolt mai megfelelői:
#   N025 szótár (hiteles alak / kézzel ellenőrizve / kapcsolással javítva) és N014 átnevezési konkordancia, kerület + utcanévtörzs szerint
exec(open('/home/claude/N033/N033_ellenorzes.py').read())
ALT=collections.defaultdict(collections.Counter)
_s=pd.read_csv('/home/claude/N025/N025_utcanev_szotar_konkordancia.csv',dtype=str)
_s=_s[_s.allapot.isin(['hiteles alak','kézzel ellenőrizve','kapcsolással javítva'])&_s.mai_utca.notna()]
for k,a,m,n in zip(_s.ker.fillna(''),_s.egyseges_alak,_s.mai_utca,pd.to_numeric(_s.tetel,errors='coerce').fillna(1)):
    ALT[(k,stem(a))][m]+=n
_k=pd.read_csv('/home/claude/N014/N014_atnevezes_konkordancia.csv',sep=';',dtype=str)
for k,a,m,n in zip(_k.kerulet.fillna(''),_k.korabeli_alak,_k.mai_utca,pd.to_numeric(_k.tetel,errors='coerce').fillna(1)):
    if isinstance(m,str): ALT[(k,stem(a))][m]+=n
def alt_nevek(ker,utca):
    s=stem(utca); C=ALT.get((ker,s))
    return [m for m,_ in C.most_common()] if C else []
LOG=[]; ST=collections.Counter()
for ev in TK:
    fn=W+f'elofizetok_{ev}.json'; S=json.load(open(fn)); T=S['tetelek']; uj=[]
    for t in T:
        m=KR.match(t[4] or '')
        if not m or t[0] is None or not csatolt(t[1],t[0],ev): uj.append(t); continue
        ker=m.group(1); mh=MAI.get((ev,round(t[0],5),round(t[1],5)))
        mai,hh=(mh if mh else (None,None))
        try: h=int(hh)
        except (TypeError,ValueError):
            hm=re.search(r'(\d+)',m.group(2)); h=int(hm.group(1)) if hm else None
        p=helyez(ev,ker,m.group(2),h,varos=True) if h is not None else None
        if p and not csatolt(p[0],p[1],ev): r,ok=(p[0],p[1],p[2]),'áthelyezve (legközelebbi telefonkönyv)'
        else: r,ok=ujhely(ev,ker,mai,h) if mai else (None,'nincs mai utcanév')
        if r is None:
            for m2 in alt_nevek(ker,m.group(2)):
                if m2==mai: continue
                r2,ok2=ujhely(ev,ker,m2,h)
                if r2: r,ok,mai=r2,'áthelyezve (igazolt mai utcanévvel)',m2; break
        ST[(ev,ok)]+=1
        LOG.append(dict(ev=ev,id=t[9],cim=t[4],mai_utca=mai,regi_lon=t[0],regi_lat=t[1],eredmeny=ok,
                        uj_lon=round(r[1],5) if r else None,uj_lat=round(r[0],5) if r else None))
        if r: t[0],t[1]=round(r[1],5),round(r[0],5); t[8]=1 if r[2]=='hazszam' else 0; uj.append(t)
    S['tetelek']=uj; json.dump(S,open(fn,'w'),ensure_ascii=False,separators=(',',':'))
L=pd.DataFrame(LOG); L.to_csv('/home/claude/N033/N033r_bekebelezett_naplo.csv',sep=';',index=False,encoding='utf-8-sig')
out={f'{e}|{k}':v for (e,k),v in sorted(ST.items())}
out['osszesen']=len(L); out['athelyezve']=int(L.eredmeny.str.startswith('áthelyezve').sum()); out['lekerult']=int((~L.eredmeny.str.startswith('áthelyezve')).sum())
json.dump(out,open('/home/claude/N033/N033r_stat.json','w'),ensure_ascii=False,indent=1); print(json.dumps(out,ensure_ascii=False))
