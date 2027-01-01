# N033q – Bűnös város (BFL büntetőügyek, 1890–1949): a lakcímek helye a legközelebbi telefonkönyv szerint,
# mind a tíz kötetből (1906, 1917, 1929, 1936, 1945–1950), az ellenőrzött (N033b) telefonkönyvi helyekkel (N032a helyez()).
# Döntés (mint az N032c-ben és az N033m-ben):
#   – van telefonkönyvi hely: az marad; ha az eddigi (B003) helytől ≥200 m-re van, és a nyomtatott utcán nincs rajta (60 m),
#     az eddigi viszont igen, az eddigi hely marad;
#   – nincs telefonkönyvi hely: az eddigi B003-hely kiegészítő, ha a régi város területén van és a kerület-ellenőrzésen nem bukik el; különben nincs hely.
#   – budapesti lakcím 1950 előtt csak a régi város területére eshet (N032a csatolt(): a mai I–III. és V–XIV. kerület, 100 m türéssel).
# Az 1890 előtti és 1949 utáni ügyek változatlanok (a honlap csak 1890–1949-et mutatja).
# Bemenet (csak olvasva): B003_ugy_szemely_geo.csv (23_bunugy/B003/B003_tablak.zip). Kimenet: új változat, N033_B003_ugy_szemely_geo.csv.
import os, re, json, collections, pandas as pd, numpy as np
os.chdir('/home/claude/N033/haz'); exec(open('N032a_legkozelebbi_telefonkonyv.py').read())
exec(open('/home/claude/N033/N033_ellenorzes.py').read())
IN='/home/claude/N033/bfl/in/B003_ugy_szemely_geo.csv'; OUT='/home/claude/N033/bfl/'
D=pd.read_csv(IN,dtype=str,keep_default_na=False)
ROMN=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX','XXI','XXII']
def rom(k):
    try: i=int(float(k))
    except ValueError: return ''
    return ROMN[i-1] if 1<=i<=22 else ''
def h1(s):
    m=re.match(r'\s*(\d+)',s or ''); return int(m.group(1)) if m else None
D['regi_lat']=D.lat; D['regi_lon']=D.lon; D['regi_pontossag']=D.geo_pontossag; D['regi_modszer']=D.geo_modszer
D['hely_forras']=''; D['tav_regitol_m']=''
ev=pd.to_numeric(D.ev,errors='coerce')
cel=(D.bp=='1')&D.cim_szint.isin(['hazszam','utca'])&ev.between(1890,1949)
ST=collections.Counter(); cache={}
for i in D.index[cel]:
    r=D.loc[i]; e=int(ev[i]); ker=rom(r.kerulet); utca=r.utca; h=h1(r.hazszam) if r.cim_szint=='hazszam' else None
    key=(e,ker,utca,h)
    if key not in cache: cache[key]=helyez(e,ker,utca,h,varos=True) if h is not None else None   # budapesti lakcím: csak a régi város területén
    p=cache[key]; la0=float(r.regi_lat) if r.regi_lat else None; lo0=float(r.regi_lon) if r.regi_lon else None
    if p:
        la,lo,pt,mod,kot=p
        if la0 is not None:
            d=float(np.hypot((la-la0)*111320,(lo-lo0)*75300)); D.at[i,'tav_regitol_m']=str(round(d))
            if d>=200:
                nu=utca_ok(utca,None,lo,la); ru=utca_ok(utca,r.geo_mai_utca,lo0,la0)
                if nu is False and ru is True:
                    D.at[i,'hely_forras']='eddigi hely (a telefonkönyvi hely nincs a nyomtatott utcán)'; ST['regi_marad_utca_miatt']+=1; continue
                ST['athelyezve_200m']+=1
            else: ST['egyezik_200m']+=1
        else: ST['uj_hely']+=1
        D.at[i,'lat']=str(round(la,6)); D.at[i,'lon']=str(round(lo,6)); D.at[i,'geo_pontossag']=pt
        D.at[i,'geo_modszer']=f'telefonkonyv_{kot}'; D.at[i,'hely_forras']=mod; ST['telefonkonyv']+=1; ST[f'kotet_{kot}']+=1
    elif la0 is not None:
        kk=keruletben(e,ker,la0,lo0) if ker else None
        if csatolt(la0,lo0,e):
            for c in ('lat','lon','geo_mai_utca','geo_modszer','kerulet_geo'): D.at[i,c]=''
            D.at[i,'geo_pontossag']='nincs'; D.at[i,'hely_forras']='nincs hely: az eddigi hely a városterületen kívül volt'; ST['kimarad_regi_varoson_kivul']+=1
        elif kk is False:
            for c in ('lat','lon','geo_mai_utca','geo_modszer','kerulet_geo'): D.at[i,c]=''
            D.at[i,'geo_pontossag']='nincs'; D.at[i,'hely_forras']='nincs hely: az eddigi hely a kerület-ellenőrzésen elbukott'; ST['kimarad_regi_rossz_keruletben']+=1
        else:
            D.at[i,'hely_forras']='kiegészítő: az eddigi (B003) hely'; ST['kiegeszito_regi']+=1; ST['kiegeszito_regi_'+r.regi_pontossag]+=1
    else: ST['nincs_hely']+=1
ST['cel_tetel']=int(cel.sum()); ST['helyen_most']=int((cel&(D.lat!='')).sum()); ST['helyen_eddig']=int((cel&(D.regi_lat!='')).sum())
for sz,a,b in [('1890–1918',1890,1918),('1919–1920',1919,1920),('1921–1927',1921,1927),('1928–1944',1928,1944),('1945–1949',1945,1949)]:
    m=cel&ev.between(a,b); ST[f'helyen_{sz}']=[int((m&(D.regi_lat!='')).sum()),int((m&(D.lat!='')).sum())]
D.to_csv(OUT+'N033_B003_ugy_szemely_geo.csv',index=False,encoding='utf-8-sig')
json.dump(ST,open(OUT+'N033q_bfl_helyek_stat.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(ST,ensure_ascii=False))
