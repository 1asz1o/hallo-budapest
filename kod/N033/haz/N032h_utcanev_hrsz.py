# N032h – Utcanév-hiba a jegyzék saját adataiból: ha a tétel helyrajzi száma ÉS házszáma együtt egy 1933-as házra mutat,
# de a nyomtatott (OCR-rel beolvasott) utcanév szerinti telefonkönyvi hely ≥200 m-re van tőle és az utcanév is más,
# akkor az utcanév a beolvasás hibája (jellemzően kimaradt utcafejléc: a következő utca házai az előző utca nevét kapják).
# Próba: a tulajdonosnév egyezése ezeken a párokon (ha a pár helyes, a váltás aránya a biztos kapcsolatokéhoz hasonló).
# Javítás: az utcanév az 1933-as ház utcája, és a tétel ezzel kerül a legközelebbi telefonkönyv szerinti helyére.
import pandas as pd, numpy as np, re, unicodedata, json, sys
exec(open('N032a_legkozelebbi_telefonkonyv.py').read())
fold=lambda s: unicodedata.normalize('NFKD',(s if isinstance(s,str) else '').lower()).encode('ascii','ignore').decode()
TIPSZO={'utca','utcza','uteza','ut','ter','korut','krt','u','rakpart','koz','sor','fasor','utja','tere','utea','uica'}
def stem(s):
    s=fold(s); s=re.sub(r'^\s*[ivxl]{1,5}\.\s*','',s); s=re.sub(r'[^a-z ]',' ',s)
    return ''.join(x for x in s.split() if x not in TIPSZO)
def h1(s):
    m=re.match(r'\s*(\d+)',str(s or '')); return int(m.group(1)) if m else None
hr=lambda s: re.sub(r'\s','',str(s or '')).strip('.') or None
O=pd.read_pickle('hazjegyzekek_vegso_hely.pkl')
t=pd.read_csv('/home/claude/N016/048_haztulajdonosok_1933_N016.csv',sep=';',dtype=str,low_memory=False).drop_duplicates('haz_id').set_index('haz_id')
H33=O[1933].drop_duplicates('haz_id').set_index('haz_id')
L=pd.read_csv('/home/claude/N024/N024_hazkapcsolas.csv',dtype=str)
src=open('/home/claude/N033/haz/work/ing38/173b_tulajdonosvaltas_idozites.py').read()
_g={}; exec(src.split('T38 = json.load')[0],_g); exec('from rapidfuzz import fuzz',_g); _g['nevtorzs']=_g['torzs']
exec(src.split('def nevtorzs(n): return torzs(n)\n')[1].split("A = {r['haz_id']")[0],_g); TV=_g['tulajdonos_valt']
TIPX={'magan':'maganszemely','ceg':'ceg','kozt':'fovaros'}
def a33(h):
    r=t.loc[h].to_dict(); return {k:(None if isinstance(v,float) and v!=v else v) for k,v in r.items()}
RSZ={1926:'regi',1931:'regi',1942:'uj'}
ST={}
for ev in (1926,1931,1942):
    d=O[ev]; l=L[L.ev==str(ev)].set_index('haz_id')
    h33=d.haz_id.map(l.haz1933_N024); ok=h33.isin(t.index)
    heq=pd.Series([ok_ and h1(a)==h1(b) and h1(a) is not None for ok_,a,b in zip(ok,d.hazszam,h33.map(t.hazszam))],index=d.index)
    req=pd.Series([ok_ and hr(a)==hr(b) and hr(a) is not None for ok_,a,b in zip(ok,d.helyrajzi_szam,h33.map(t.helyrajzi_szam))],index=d.index)
    la33=h33.map(H33.lat_v); lo33=h33.map(H33.lon_v)
    tav33=np.hypot((d.lat_v-la33)*111320,(d.lon_v-lo33)*75300)
    mas=d.utca.map(stem).str[:4]!=h33.map(t.utca).map(stem).str[:4]
    c=heq&req&mas&(tav33>=200)&d.lat_v.notna()
    # próba: tulajdonosváltás aránya a gyanús párokon és az összes hrsz+házszám páron
    def valt(ix):
        v=[TV({'tulajdonos_nev':d.at[i,'tulajdonos_nev'],'tulajdonos_tipus':TIPX.get(d.at[i,'tulajdonos_tipus'],d.at[i,'tulajdonos_tipus'])},a33(h33[i])) for i in ix if isinstance(d.at[i,'tulajdonos_nev'],str)]
        return round(float(np.mean(v)),3), len(v)
    p_gy=valt(d.index[c]); p_ossz=valt(d.index[heq&req&~c])
    # javítás: újrahelyezés a 1933-as ház utcanevével
    uj=[helyez(ev,k,t.at[h,'utca'],h1(hs),rsz=RSZ[ev]) for k,h,hs in zip(d.kerulet[c],h33[c],d.hazszam[c])]
    d['utca_javitott']=None; d.loc[c,'utca_javitott']=h33[c].map(t.utca)
    ujla=pd.Series([r[0] if r else np.nan for r in uj],index=d.index[c]); ujlo=pd.Series([r[1] if r else np.nan for r in uj],index=d.index[c])
    ujm=pd.Series([r[3] if r else None for r in uj],index=d.index[c]); ujp=pd.Series([r[2] if r else None for r in uj],index=d.index[c])
    t2=np.hypot((ujla-la33[c])*111320,(ujlo-lo33[c])*75300)
    van=ujla.notna()
    # ha az új utcanévvel sincs telefonkönyvi hely, a kapcsolt 1933-as ház helye (kiegészítő)
    d.loc[c,'lat_v']=np.where(van,ujla,la33[c]); d.loc[c,'lon_v']=np.where(van,ujlo,lo33[c])
    d.loc[c,'pont_v']=np.where(van,ujp,h33[c].map(H33.pont_v))
    d.loc[c,'hely_forras']=np.where(van,ujm.fillna('')+' (utcanév a helyrajzi szám szerint javítva)','kiegészítő: a helyrajzi szám szerint kapcsolt 1933-as ház helye')
    ST[ev]=dict(hrsz_hazszam_par=int((heq&req).sum()),gyanus_utcanev=int(c.sum()),
                valtas_arany_gyanus=p_gy, valtas_arany_tobbi_hrsz_par=p_ossz,
                ujrahelyezve_telefonkonyvbol=int(van.sum()),ebbol_200m_belul_az_1933_hazhoz=int((t2<200).sum()),kiegeszito_1933_haz=int((~van).sum()),
                futamok_oldal_utca=int(d[c].groupby(['oldal','utca']).ngroups) if 'oldal' in d else None)
    print(ev,json.dumps(ST[ev],ensure_ascii=False))
    O[ev]=d
pd.to_pickle(O,'hazjegyzekek_vegso_hely_h.pkl'); json.dump(ST,open('N032h_utcanev_hrsz_stat.json','w'),ensure_ascii=False,indent=1)
