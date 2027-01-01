# N032b – a házjegyzékek (1926, 1931, 1933, 1942) tételeinek helye a „legközelebbi telefonkönyv” elve szerint; összevetés a mostani hellyel
import pandas as pd, numpy as np, json
exec(open('N032a_legkozelebbi_telefonkonyv.py').read())
I='/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/'
J={1926:('177_haztulajdonosok_1926.csv',';','lat','lon'),1931:('174_hazjegyzek_1931.csv',';','lat','lon'),
   1933:('048_haztulajdonosok_1933_N016.csv',';','lat_N016','lon_N016'),1942:('172_ingatlanok_1942.csv',',','lat','lon')}
OUT={}; ST={}
RSZ={1926:'regi',1931:'regi',1933:'regi',1942:'uj'}   # az 1931-es és 1933-as jegyzék még a régi (I–X.) kerületbeosztást használja
for ev,(f,sep,cla,clo) in J.items():
    d=pd.read_csv(I+f,sep=sep,dtype=str,low_memory=False)
    d=d[d.tetel_tipus=='ingatlan'].copy()
    d['h']=pd.to_numeric(d.hazszam.str.extract(r'(\d+)')[0],errors='coerce')
    cache={}
    res=[]
    for k,u,h in zip(d.kerulet.fillna(''),d.utca.fillna(''),d.h):
        key=(k,u,h)
        if key not in cache: cache[key]=helyez(ev,k,u,h if h==h else None,rsz=RSZ[ev])
        res.append(cache[key])
    d['uj_lat']=[r[0] if r else np.nan for r in res]; d['uj_lon']=[r[1] if r else np.nan for r in res]
    d['uj_pont']=[r[2] if r else None for r in res]; d['uj_modszer']=[r[3] if r else None for r in res]; d['uj_kotet']=[r[4] if r else None for r in res]
    d['regi_lat']=pd.to_numeric(d[cla],errors='coerce'); d['regi_lon']=pd.to_numeric(d[clo],errors='coerce')
    d['tav']=np.hypot((d.uj_lat-d.regi_lat)*111320,(d.uj_lon-d.regi_lon)*75300)
    d['regi_keruletben']=[keruletben(ev,k,la,lo,rsz=RSZ[ev]) if la==la else None for k,la,lo in zip(d.kerulet,d.regi_lat,d.regi_lon)]
    van=d.uj_lat.notna(); regi=d.regi_lat.notna()
    st=dict(tetel=len(d),eddig_helyen=int(regi.sum()),uj_hellyel=int(van.sum()),
            uj_csak_most=int((van&~regi).sum()),most_sincs=int((~van&regi).sum()),
            egyezik_50m=int((d.tav<50).sum()),elter_50_200=int(((d.tav>=50)&(d.tav<200)).sum()),elter_200m_felett=int((d.tav>=200).sum()),
            kotet=d.uj_kotet.value_counts().to_dict(),modszer=d.uj_modszer.fillna('').str.replace(r'\(.*\)','',regex=True).value_counts().head(8).to_dict(),
            pontossag=d.uj_pont.value_counts().to_dict(),regi_kerulettel_utkozik=int((d.regi_keruletben==False).sum()))
    print(ev,json.dumps(st,ensure_ascii=False)); OUT[ev]=d; ST[ev]=st
pd.to_pickle(OUT,'hazjegyzekek_uj_hely.pkl'); json.dump(ST,open('N032_hazjegyzek_hely_stat.json','w'),ensure_ascii=False,indent=1,default=int)
