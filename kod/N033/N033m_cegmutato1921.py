# N033m – Cégmutató 1921: a főtelepcímek helye a legközelebbi telefonkönyv szerint (1917, majd 1929, 1906, 1936 …; N032a),
# az eddigi (168-as, címtár szerinti) hely csak kiegészítő. Döntés (mint az N032c-ben): a telefonkönyvi hely marad, kivéve ha a nyomtatott
# utcán nincs rajta (60 m), a régi viszont igen; a régi hely kerület-ellenőrzésen is átesik.
import os, sys, re, json, pandas as pd, numpy as np
os.chdir('/home/claude/N033/haz'); exec(open('N032a_legkozelebbi_telefonkonyv.py').read())   # N033: az ellenőrzött (N033b) telefonkönyvi helyekkel
# Bemenet: az élő honlap eredeti cegek_1921.json-ja (a futás előtt w/site/data-ba másolva); a szkript ezt írja felül.
exec(open('/home/claude/N033/N033_ellenorzes.py').read())
G=pd.read_csv('/mnt/user-data/uploads/AI_BP_TELEFON/19_cegmutato_1921/168_cegmutato_1921_geo.csv',dtype=str)
C=json.load(open('/home/claude/N033/w/site/data/cegek_1921.json')); IX={t[8]:t for t in C['tetelek']}
G=G[G.cm_id.isin(IX)].copy()
def h1(s):
    m=re.match(r'\s*(\d+)',str(s or '')); return int(m.group(1)) if m else None
cache={}; res=[]
for r in G.itertuples():
    t=IX[r.cm_id]; ker=(re.match(r'^\s*([IVX]+)\.',t[5]) or [None,''])[1] or (r.cim_kerulet or '')
    key=(ker,r.cim_utca,h1(r.cim_hazszam))
    if key not in cache: cache[key]=helyez(1921,ker,r.cim_utca,h1(r.cim_hazszam),rsz='regi')
    res.append(cache[key])
G['p']=res
D=[]; ST=dict(tetel=len(G),telefonkonyv=0,kiegeszito_regi=0,egyezik_200m=0,athelyezve_200m=0,regi_marad_utca_miatt=0,regi_varoson_kivul_torolve=0)
for r in G.itertuples():
    t=IX[r.cm_id]; lo0,la0=t[0],t[1]; p=r.p
    cimtxt=(r.cim_kerulet or '')+'. '+(r.cim_utca or '')
    if p:
        la,lo,pt,mod,kot=p[0],p[1],p[2],p[3],p[4]
        d=float(np.hypot((la-la0)*111320,(lo-lo0)*75300))
        if d>=200:
            nu=utca_ok(cimtxt,None,lo,la); ru=utca_ok(cimtxt,None,lo0,la0)
            if nu is False and ru is True: ST['regi_marad_utca_miatt']+=1; D.append((r.cm_id,'régi (utca)',d)); continue
            ST['athelyezve_200m']+=1
        else: ST['egyezik_200m']+=1
        t[0],t[1]=round(lo,5),round(la,5); t[6]=0 if pt=='hazszam' else 1
        ST['telefonkonyv']+=1; D.append((r.cm_id,f'{kot}-es telefonkönyv: {mod}',d))
    elif ker and lo0 is not None and csatolt(la0,lo0,1921):
        t[0],t[1]=None,None; ST['regi_varoson_kivul_torolve']+=1; D.append((r.cm_id,'nincs hely: a 168-as hely a városterületen kívül volt',None))
    else:
        ST['kiegeszito_regi']+=1; D.append((r.cm_id,'kiegészítő: a 168-as címtári hely',None))
C['forras']=C['forras']+' Hely (2026. december): a legközelebbi telefonkönyv szerint (elsőként az 1917-es), a korábbi címtári hely csak kiegészítő.'
C['tetelek']=[t for t in C['tetelek'] if t[0] is not None]   # hely nélkül nem kerül a térképre
json.dump(C,open('/home/claude/N033/w/site/data/cegek_1921.json','w'),ensure_ascii=False,separators=(',',':'))
pd.DataFrame(D,columns=['cm_id','hely_forras','tav_regitol_m']).to_csv('/home/claude/N033/N033m_cegmutato1921_hely.csv',sep=';',index=False)
json.dump(ST,open('/home/claude/N033/N033m_cegmutato1921_stat.json','w'),ensure_ascii=False,indent=1); print(ST)
