# N032d – a Háztulajdon fül rétegeinek újraszámolása a házjegyzékek új (legközelebbi telefonkönyv szerinti) helyével
# A mutatók a meglévő szkriptek (100_racs B, 172c, 173c, 174d, 177c, 207a) változatlan logikájával készülnek;
# a bemeneti táblákban a hely (lat, lon, pontosság) és az 1933-as házkapcsolat változik: a legfrissebb (N024) kapcsolat, az 1:1 („biztos”) szabállyal (N032g);
# az 1931→1933 váltást és az 1926-os bérarányt (177b) az új biztos kapcsolatokra számoljuk újra, az 1938-as időzítést (173b) újrafuttatjuk.
import pandas as pd, numpy as np, json, os, shutil, subprocess, sys, math
W='/home/claude/N033/haz/work/'; I='/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/'; K='/mnt/user-data/uploads/AI_BP_TELEFON/03_kod/'
O=pd.read_pickle('hazjegyzekek_vegso_hely_i.pkl')   # N032c + N032h (utcanév-javítás a jegyzék saját hrsz-e szerint) + N032i (kereszt-ellenőrzés)
def num(x):
    try:
        v=float(x); return None if math.isnan(v) else (int(v) if v.is_integer() else v)
    except: return None
def bol(x): return x in ('True','true','1',True)
def rec(df,szam=(),logikai=()):
    out=[]
    for r in df.to_dict('records'):
        for k,v in list(r.items()):
            if isinstance(v,float) and math.isnan(v): r[k]=None
        for k in szam:
            if k in r: r[k]=num(r[k])
        for k in logikai:
            if k in r: r[k]=bol(r[k])
        out.append(r)
    return out
PONT={'hazszam':'hazszam','hazszam_kozeli':'hazszam_kozeli'}
KB=pd.read_pickle('/home/claude/N033/haz/kapcsolatok_N024_biztos.pkl')   # év → DataFrame(haz1933, biztos), index haz_id
src=open(W+'ing38/173b_tulajdonosvaltas_idozites.py').read()
_g={}; exec(src.split('T38 = json.load')[0], _g); exec('from rapidfuzz import fuzz', _g); _g['nevtorzs']=_g['torzs']
exec(src.split('def nevtorzs(n): return torzs(n)\n')[1].split("A = {r['haz_id']")[0], _g); TV=_g['tulajdonos_valt']
TIPX={'magan':'maganszemely','ceg':'ceg','kozt':'fovaros'}
# ---- 1933
d33=pd.read_csv(I+'048_haztulajdonosok_1933_N016.csv',sep=';',dtype=str,low_memory=False).astype(object)
v=O[1933].set_index(O[1933].index)
d33.loc[v.index,'lat']=v.lat_v.map(lambda x: '' if x!=x else f'{x:.6f}'); d33.loc[v.index,'lon']=v.lon_v.map(lambda x: '' if x!=x else f'{x:.6f}')
d33.loc[v.index,'geo_pontossag']=v.pont_v.fillna('nincs').replace({'utca_idogep':'utca_idogep'})
d33.loc[v.index,'hely_forras']=v.hely_forras
os.makedirs('/home/claude/N033/haz/work/csv',exist_ok=True)
d33.to_csv(W+'csv/048_haztulajdonosok_1933.csv',sep=';',index=False,encoding='utf-8-sig')
g33=rec(d33,szam=('lat','lon','akb_pengo','amb_pengo','emelet','terulet_m2','terulet_negyszogol'))
json.dump(g33,open(W+'ing/ing1933_geo.json','w'),ensure_ascii=False)
# ---- 1942
d42=pd.read_csv(I+'172_ingatlanok_1942.csv',dtype=str,low_memory=False).astype(object)
v=O[1942]
d42.loc[v.index,'lat']=v.lat_v; d42.loc[v.index,'lon']=v.lon_v; d42.loc[v.index,'geo_pontossag']=v.pont_v
k=KB[1942]; bz=d42.haz_id.map(k.biztos).fillna(False).astype(bool)
d42['haz1933']=d42.haz_id.map(k.haz1933).where(bz,None); d42['kapcs_biztos']=np.where(bz,'True','False')   # a változási mutatók csak a biztos kapcsolatokon (H007)
g42=rec(d42,szam=('lat','lon','emelet','ak_pengo','am_pengo','adomentes_lejarat','adomentes_evek','terulet_negyszogol'),logikai=('kozponti_futes','melegviz','lift','allando_adomentes','kapcs_biztos','no'))
json.dump(g42,open(W+'ing/ing1942_geo.json','w'),ensure_ascii=False)
# ---- 1931
d31=pd.read_csv(I+'174_hazjegyzek_1931.csv',sep=';',dtype=str,low_memory=False).astype(object)
v=O[1931]
d31.loc[v.index,'lat']=v.lat_v; d31.loc[v.index,'lon']=v.lon_v
k=KB[1931]; bz=d31.haz_id.map(k.biztos).fillna(False).astype(bool)
d31['haz1933']=d31.haz_id.map(k.haz1933); d31['kapcs_biztos']=np.where(bz,'True','False')
T33=d33.drop_duplicates('haz_id').set_index('haz_id')
def _a(h):
    r=T33.loc[h].to_dict(); return {kk:(None if isinstance(v,float) and v!=v else v) for kk,v in r.items()}
d31['valt_31_33']=[ (str(TV({'tulajdonos_nev':n,'tulajdonos_tipus':TIPX.get(tp,tp)},_a(h))) if b and isinstance(h,str) and h in T33.index else None) for n,tp,h,b in zip(d31.tulajdonos_nev,d31.tulajdonos_tipus,d31.haz1933,bz)]
g31=rec(d31,szam=('lat','lon'),logikai=('nev_gyanus','kapcs_biztos'))
for r in g31: r['valt_31_33']=None if r.get('valt_31_33') in (None,'') else bol(r['valt_31_33'])
json.dump(g31,open(W+'ing31/ing1931_kapcs.json','w'),ensure_ascii=False)
# ---- 1926
d26=pd.read_csv(I+'177_haztulajdonosok_1926.csv',sep=';',dtype=str,low_memory=False).astype(object)
v=O[1926]
d26.loc[v.index,'lat']=v.lat_v; d26.loc[v.index,'lon']=v.lon_v
k=KB[1926]; bz=d26.haz_id.map(k.biztos).fillna(False).astype(bool)
d26['haz1933']=d26.haz_id.map(k.haz1933); d26['biztos33']=np.where(bz,'True','False')
g26=rec(d26,szam=('lat','lon','emelet','ak_aranykorona','terulet_negyszogol'),logikai=('biztos33',))
json.dump(g26,open(W+'ing26/ing1926_kapcs.json','w'),ensure_ascii=False)
# 177b újraszámolva az új biztos kapcsolatokra (a régi kapcsolatokon a 177b-t tételre és arányra pontosan visszaadja)
f=lambda x: pd.to_numeric(x,errors='coerce')
x=d26[(d26.tetel_tipus=='ingatlan')&(d26.biztos33=='True')&d26.haz1933.isin(T33.index)].copy()
x['ak1917']=f(x.ak_aranykorona); x['p1933']=f(x.haz1933.map(T33.akb_pengo)).fillna(0)+f(x.haz1933.map(T33.amb_pengo)).fillna(0)
x=x[(x.ak1917>0)&(x.p1933>0)]
b42=d42[d42.kapcs_biztos=='True'].drop_duplicates('haz1933').set_index('haz1933')
x['p1942']=(f(x.haz1933.map(b42.ak_pengo)).fillna(0)+f(x.haz1933.map(b42.am_pengo)).fillna(0)).replace(0,np.nan)
x['em26']=f(x.emelet); x['em33']=f(x.haz1933.map(T33.emelet)); x['arany_33_17']=x.p1933/x.ak1917
b=x.rename(columns={'haz_id':'haz1926'})[['haz1926','haz1933','kerulet','lat','lon','ak1917','p1933','p1942','em26','em33','arany_33_17']]
b.to_csv('/home/claude/N033/haz/N032_177b_berjovedelem_1917_1933_1942.csv',sep=';',index=False,encoding='utf-8-sig')
json.dump(rec(b,szam=('lat','lon','ak1917','p1933','p1942','em26','em33','arany_33_17')),open(W+'ing26/177b_berjovedelem.json','w'),ensure_ascii=False)
# ---- 1938 időzítés: a 173b újrafuttatása az új biztos 1942→1933 kapcsolatokon (a hely az 1942-es ház új helye)
t38=pd.read_csv(I+'173_haztulajdonosok_1938.csv',sep=';',dtype=str).astype(object)
json.dump(rec(t38),open(W+'ing38/ing1938.json','w'),ensure_ascii=False)
s38=src.replace("'/home/claude/work/","'"+W)
open(W+'ing38/173b_futtat.py','w').write(s38)
r=subprocess.run([sys.executable,W+'ing38/173b_futtat.py'],capture_output=True,text=True); print(r.stdout[-800:], r.stderr[-1500:])
print('bemenetek kész', len(g33),len(g42),len(g31),len(g26),len(b))
