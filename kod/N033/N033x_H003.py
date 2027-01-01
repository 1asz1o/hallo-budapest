# N033x – a Hálózatkutatás fül céghálója (H003) újraépítése a végleges helyekkel. A H003 logikája változatlan; a bemenetek közül
#   048_haztulajdonosok_1933.csv  → az N033 házhelyekkel (haz/work/csv, az N032d kimenete)
#   048_hallo_budapest_1929-1933.gpkg → másolat, a tetel tábla lat/lon mezői: 1929-es betűrendes tételek (TK1929B) a végleges, ellenőrzött
#                                       helyből (V_ellenorzott), szaknévsori tételek (TK1929SZ) az N033s v2 táblából; hely nélkül NULL
#   168_cegmutato_1921_geo.csv → másolat, a lat/lon/pontossag az N033m-ben (legközelebbi telefonkönyv) kapott helyből
# A közjegyzői okiratsor (164) és a cégazonosítók (H001) változatlanok.
import os, shutil, sqlite3, json, subprocess, pandas as pd, numpy as np
H='/home/claude/N033/h003/'; I=H+'in/'; O=H+'out/'
for d in (I,O): os.makedirs(d,exist_ok=True)
N='/mnt/user-data/uploads/AI_BP_TELEFON/10_halozat/'
for f in ('H001_kj_cegnev_konkordancia_javitas.py','H001_kj_cegnev_megfeleltetes.csv','H001_kj_cegek_egyseges.csv','164_kj_kapcsolatok.csv'):
    shutil.copy(N+f,I+f)
shutil.copy('/home/claude/N033/haz/work/csv/048_haztulajdonosok_1933.csv',I+'048_haztulajdonosok_1933.csv')
# gpkg
g=I+'048_hallo_budapest_1929-1933.gpkg'; shutil.copy('/mnt/user-data/uploads/AI_BP_TELEFON/11_adatbazis/048_hallo_budapest_1929-1933.gpkg',g); os.chmod(g,0o644)
A=pd.read_pickle('/home/claude/N016/out_a.pkl'); V=pd.read_pickle('/home/claude/N033/V_ellenorzott.pkl')
m=(A.ev==1929).values; P={i:(la,lo) for i,la,lo in zip(A.id[m],V.lat[m],V.lon[m])}
S=pd.read_csv('/home/claude/N033/N033_037_BPTEL_1929_szaknevsor_tetelek_v2.csv',sep=';',dtype=str)
for i,la,lo in zip(S.sz_id,S.geo_lat,S.geo_lon): P[i]=(float(la),float(lo)) if isinstance(la,str) else (np.nan,np.nan)
con=sqlite3.connect(g)
for (tn,) in con.execute("select name from sqlite_master where type='trigger'").fetchall(): con.execute(f'drop trigger "{tn}"')   # a GPKG térbeli triggerei (ST_IsEmpty) itt nem futnak; a H003 csak a lat/lon mezőket olvassa
st={'frissitve':0,'hely_nelkul':0,'nincs_az_N016_tablaban':0}
rows=con.execute('select fid,tetel_id from tetel').fetchall()
upd=[]
for fid,tid in rows:
    if tid not in P: st['nincs_az_N016_tablaban']+=1; upd.append((None,None,fid)); continue
    la,lo=P[tid]
    if la!=la: st['hely_nelkul']+=1; upd.append((None,None,fid))
    else: st['frissitve']+=1; upd.append((float(la),float(lo),fid))
con.executemany('update tetel set lat=?, lon=? where fid=?',upd); con.commit(); con.close()
# 168
c=pd.read_csv('/mnt/user-data/uploads/AI_BP_TELEFON/19_cegmutato_1921/168_cegmutato_1921_geo.csv',dtype=str)
C={t[8]:t for t in json.load(open('/home/claude/N033/w/site/data/cegek_1921.json'))['tetelek']}
PT={0:'hazszam',1:'szomszed_hazszam',2:'utca'}
c['lat']=[str(C[k][1]) if k in C else '' for k in c.cm_id]; c['lon']=[str(C[k][0]) if k in C else '' for k in c.cm_id]
c['pontossag']=[PT.get(C[k][6],'utca') if k in C else 'nincs' for k in c.cm_id]
c.to_csv(I+'168_cegmutato_1921_geo.csv',index=False,encoding='utf-8')
print('gpkg',st)
K='/mnt/user-data/uploads/AI_BP_TELEFON/03_kod/H003/'
for f,args in (('H003_halozat_ujraepites.py',[I,O]),('H003b_abrak.py',[O])):
    r=subprocess.run(['python3',K+f]+args,capture_output=True,text=True,cwd=H)
    print('==',f,r.returncode); print(r.stdout[-2500:] if r.returncode==0 else r.stderr[-2500:])
