# N033y – az N004/N005 lánc (lakók és házak: összekötés, keveredés, lejtő, tőkeáramlás, nagyüzem-környezet; ábrák) újrafuttatása
# a végleges helyekkel. A szkriptek logikája változatlan; a bemeneti alapmappa (BASE) egy munkamappa, amelyben:
#   08_honlap/hallo-budapest/data/elofizetok_<év>.json → a végleges (N033) pontfájlok
#   12_ingatlan_cimtar/048_haztulajdonosok_1933.csv    → az N033 házhelyekkel (N032d kimenete)
#   12_ingatlan_cimtar/172_ingatlanok_1942.csv         → másolat, a lat/lon/geo_pontossag az N033 végső 1942-es helyből (haz_id szerint)
#   07_szaknevsor/037_BPTEL_1929_szaknevsor_tetelek.csv → az N033s v2 tábla
#   minden más (03_kod, 07_szaknevsor/183*, 173, 177b) az eredeti, csak olvasva.
import os, shutil, subprocess, pandas as pd, numpy as np
U='/mnt/user-data/uploads/AI_BP_TELEFON/'; B='/home/claude/N033/n004/base/'; O='/home/claude/N033/n004/out/'
for d in ('03_kod','07_szaknevsor','08_honlap/hallo-budapest/data','12_ingatlan_cimtar'): os.makedirs(B+d,exist_ok=True)
os.makedirs(O+'honlap_img',exist_ok=True)
def ln(src,dst):
    if os.path.lexists(B+dst): os.remove(B+dst)
    os.symlink(src,B+dst)
ln(U+'03_kod/037_agazati_besorolas.py','03_kod/037_agazati_besorolas.py')
ln(U+'07_szaknevsor/183b_rovat_agazat_kapcsolas.py','07_szaknevsor/183b_rovat_agazat_kapcsolas.py')
ln(U+'07_szaknevsor/183_BPTEL_1936_szaknevsor_tetelek.csv','07_szaknevsor/183_BPTEL_1936_szaknevsor_tetelek.csv')
ln('/home/claude/N033/N033_037_BPTEL_1929_szaknevsor_tetelek_v2.csv','07_szaknevsor/037_BPTEL_1929_szaknevsor_tetelek.csv')
for ev in (1906,1917,1929,1936,1945,1946,1947,1948,1949,1950):
    ln(f'/home/claude/N033/w/site/data/elofizetok_{ev}.json',f'08_honlap/hallo-budapest/data/elofizetok_{ev}.json')
ln('/home/claude/N033/haz/work/csv/048_haztulajdonosok_1933.csv','12_ingatlan_cimtar/048_haztulajdonosok_1933.csv')
for f in ('173_haztulajdonosok_1938.csv','177b_berjovedelem_1917_1933_1942.csv'): ln(U+'12_ingatlan_cimtar/'+f,'12_ingatlan_cimtar/'+f)
# 172: az N033 végső 1942-es helyek
H=pd.read_pickle('/home/claude/N033/haz/hazjegyzekek_vegso_hely_i.pkl')[1942].set_index('haz_id')
c=pd.read_csv(U+'12_ingatlan_cimtar/172_ingatlanok_1942.csv',dtype=str)
la=c.haz_id.map(H.lat_v); lo=c.haz_id.map(H.lon_v); pt=c.haz_id.map(H.pont_v)
c['lat']=[f'{x:.6f}' if x==x else '' for x in la]; c['lon']=[f'{x:.6f}' if x==x else '' for x in lo]
c['geo_pontossag']=[p if isinstance(p,str) and x==x else 'nincs' for p,x in zip(pt,la)]
c.to_csv(B+'12_ingatlan_cimtar/172_ingatlanok_1942.csv',index=False,encoding='utf-8-sig')
K=U+'03_kod/N004/'; W='/home/claude/N033/n004/kod/'; os.makedirs(W,exist_ok=True)
for f in sorted(os.listdir(K)):
    s=open(K+f).read().replace("BASE = '/mnt/user-data/uploads/AI_BP_TELEFON/'","BASE = '"+B+"'")
    s=s.replace("'/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/177b","'"+B+"12_ingatlan_cimtar/177b").replace('/home/claude/N004/',O)
    open(W+f,'w').write(s)
shutil.copy('/home/claude/N004/agazat_forditas.json',O+'agazat_forditas.json') if os.path.exists('/home/claude/N004/agazat_forditas.json') else None
for f in ('N004a_osszekotes.py','N004b_keveredes.py','N004b2_lejto_es_maradas.py','N004c_tokearamlas.py','N004d_nagyuzem_kornyezet.py','N005a_abrak_honlap.py'):
    r=subprocess.run(['python3',W+f],capture_output=True,text=True,cwd=O)
    print('==',f,r.returncode); print(r.stdout[-1200:] if r.returncode==0 else r.stderr[-1800:])
