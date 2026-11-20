import csv,json,collections,unicodedata,re,sqlite3,os
import pandas as pd, geopandas as gpd
from shapely.geometry import Point
OUT='/home/claude/work/db/hallo_budapest_1929.gpkg'
if os.path.exists(OUT): os.remove(OUT)
fold=lambda s: unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode()
A=pd.read_csv('/mnt/user-data/outputs/AI_BP_TELEFON/07_szaknevsor/037_BPTEL_1929-05_tetelek_v27_agazattal.csv',sep=';',dtype=str,encoding='utf-8-sig').fillna('')
S=pd.read_csv('/mnt/user-data/outputs/AI_BP_TELEFON/07_szaknevsor/037_BPTEL_1929_szaknevsor_tetelek.csv',sep=';',dtype=str,encoding='utf-8-sig').fillna('')
R=json.load(open('/home/claude/work/net/rows.json')); rows={r['id']:r for r in R['rows']}; sur=R['sur']
# 1. forrás
forras=pd.DataFrame([
 dict(forras_id='TK1929B',nev='Budapesti távbeszélő-névsor, 1929. május – betűrendes rész',ev=1929,tipus='telefonkönyv',intezmeny='FSZEK / Hungaricana',hivatkozas='https://library.hungaricana.hu/hu/collection/fszek_budapesti_telefonkonyvek/',feldolgozas='OCR + látásmodell (025–035)'),
 dict(forras_id='TK1929SZ',nev='Budapesti távbeszélő-névsor, 1929. május – szaknévsor',ev=1929,tipus='telefonkönyv – szaknévsor',intezmeny='FSZEK / Hungaricana',hivatkozas='https://library.hungaricana.hu/hu/collection/fszek_budapesti_telefonkonyvek/',feldolgozas='OCR (037)'),
 dict(forras_id='BFLKJ',nev='BFL Közjegyzői okiratok – cégjegyzési aláírás-hitelesítések',ev=None,tipus='közjegyzői okirat',intezmeny='Budapest Főváros Levéltára / Hungaricana',hivatkozas='https://archives.hungaricana.hu/hu/lear/Kozjegyzoi/',feldolgozas='tervezett (046)'),
 dict(forras_id='INGC1933',nev='Budapesti ingatlanok címtára 1933',ev=1933,tipus='ingatlan-címtár',intezmeny='FSZEK / Hungaricana',hivatkozas='https://library.hungaricana.hu/hu/view/FszekCimNevTarak_18_016_01/',feldolgozas='tervezett')])
# 2. tételek (pont)
def num(x):
    try: return float(x)
    except: return None
T=pd.DataFrame(dict(tetel_id=A['id'],forras_id='TK1929B',oldal=A['page'],tipus=A['type'],nev=A['nev'],jelleg=A['jelleg'],kerulet=A['kerulet'],telepules=A['telepules'],utca=A['utca'],hazszam=A['hazszam'],
   kozpont=A['kozpont'],szam=A['szam'],tovabbi_szam=A['tovabbi_szam'],elofizeto_tipus=A['elofizeto_tipus'],dr=A['dr'],no=A['no'],lakas=A['lakas'],
   kanonikus_id=A['kanonikus_id'],csoport_tipus=A['csoport_tipus'],agazat=A['szak_fo_agazat'],rovatok=A['szak_rovatok'],
   mai_utca=A['geo_mai_utca'],geo_pontossag=A['geo_pontossag'],lat=A['geo_lat'].map(num),lon=A['geo_lon'].map(num),eredeti=A['raw']))
S2=pd.DataFrame(dict(tetel_id=S['sz_id'],forras_id='TK1929SZ',oldal=S['page'],tipus='szaknevsor',nev=S['nev'],jelleg=S['leiras'],kerulet=S['kerulet'],telepules='',utca=S['utca'],hazszam=S['hazszam'],
   kozpont=S['kozpont'],szam=S['szam'],tovabbi_szam=S['tovabbi_szam'],elofizeto_tipus='',dr='',no='',lakas='',kanonikus_id='',csoport_tipus='',agazat=S['agazat'],rovatok=S['rovat'],
   mai_utca='',geo_pontossag=S['geo_pontossag'],lat=S['geo_lat'].map(num),lon=S['geo_lon'].map(num),eredeti=S['raw']))
TT=pd.concat([T,S2],ignore_index=True)
g=gpd.GeoDataFrame(TT,geometry=[Point(x,y) if x==x and x is not None and y==y else None for x,y in zip(TT.lon,TT.lat)],crs='EPSG:4326')
g.to_file(OUT,layer='tetel',driver='GPKG')
# 3. személyek, családok, szervezetek
pers={};psz=[]; ceg={};csal=collections.Counter()
for tid,r in rows.items():
    if r['person']:
        k='|'.join(r['person']); pid='P'+str(abs(hash(k))%10**9)
        pers.setdefault(k,dict(szemely_id=k,vezeteknev_norm=r['person'][0],keresztnev_norm=r['person'][1],nevvariansok=set()))['nevvariansok'].add(r['nev'])
        psz.append(dict(szemely_id=k,tetel_id=tid,szerep='lakas' if r['lakas'] else ('uzleti' if r['sec'] else 'magan'),tulajdonosi_jelleg=int(r['own'])))
    if r['sec'] and (r['szervezet'] or not r['person']):
        ceg[tid]=dict(szervezet_id='C'+tid,nev=r['nev'],nev_norm=fold(r['nev']),agazat=r['sec'],tetel_id=tid)
    for f in r['fam']: csal[f]+=1
szemely=pd.DataFrame([dict(v,nevvariansok=' | '.join(sorted(v['nevvariansok']))) for v in pers.values()])
csalad=pd.DataFrame([dict(csalad_id=f,uzleti_tetel=n,szemelyes_tetel=sur.get(f,0),ritka=int(sur.get(f,0)<=6)) for f,n in csal.items()])
# 4. kapcsolatok
K=[]
for _,s in S[S.kapcs_id!=''].iterrows(): K.append(dict(tipus='szaknevsor_betuerend',honnan=s.sz_id,hova=s.kapcs_id,szerep='',bizonyossag=float(s.kapcs_pont or 0),modszer='037:'+s.kapcs_modszer,forras_id='TK1929SZ'))
for _,a in A[(A.kanonikus_id!='')&(A.kanonikus_id!=A.id)].iterrows(): K.append(dict(tipus='azonos_hivoszam_csoport',honnan=a.id,hova=a.kanonikus_id,szerep=a.csoport_tipus,bizonyossag=0.9,modszer='031',forras_id='TK1929B'))
for tid,r in rows.items():
    for f in r['fam']:
        if r['sec']: K.append(dict(tipus='ceg_csaladnev',honnan=tid,hova=f,szerep='cégnévből' ,bizonyossag=0.8 if sur.get(f,0)<=6 else 0.3,modszer='044',forras_id='TK1929B'))
for p in json.load(open('/home/claude/work/net/lakas_uzlet_parok.json')):
    pass
P=pd.DataFrame(K)
# lakás–munkahely párok azonosítóval
byp=collections.defaultdict(list)
for tid,r in rows.items():
    if r['person']: byp[tuple(r['person'])].append(r)
for k,v in byp.items():
    if len(v)<=4:
        for b in v:
            if b['sec'] and not b['lakas']:
                for h in v:
                    if h['lakas']: K.append(dict(tipus='lakas_munkahely',honnan=h['id'],hova=b['id'],szerep='azonos teljes név',bizonyossag=0.7,modszer='044',forras_id='TK1929B'))
P=pd.DataFrame(K)
# 5. üres sablonok a következő forrásokhoz
kj_okirat=pd.DataFrame(columns=['okirat_id','jelzet','ev','tipus','kozjegyzo','url','letoltve'])
kj_resztvevo=pd.DataFrame(columns=['resztvevo_id','okirat_id','nev','ceg_nev','szerep','foglalkozas','cim_szoveg','lat','lon','szemely_id','szervezet_id','tetel_id_kapcsolt'])
ingatlan=pd.DataFrame(columns=['ingatlan_id','forras_id','kerulet','utca','hazszam','hrsz','tulajdonos','lat','lon','oldal'])
con=sqlite3.connect(OUT); con.close()
import pyogrio
for name,df in [('forras',forras),('szemely',szemely),('szemely_tetel',pd.DataFrame(psz)),('szervezet',pd.DataFrame(ceg.values())),('csalad',csalad),('kapcsolat',P),
                ('kozjegyzoi_okirat',kj_okirat),('kozjegyzoi_resztvevo',kj_resztvevo),('ingatlan',ingatlan)]:
    if len(df)==0: df=pd.concat([df,pd.DataFrame([{c:'' for c in df.columns}])]).iloc[0:0]
    pyogrio.write_dataframe(df.astype(object).where(df.notna(),None) if len(df) else df,OUT,layer=name,driver='GPKG',append=False) if False else None
print(len(TT),len(szemely),len(ceg),len(csalad),len(P))
# nem térbeli táblák írása sqlite-ba (GPKG attribútumtáblaként regisztrálva)
con=sqlite3.connect(OUT)
for name,df in [('forras',forras),('szemely',szemely),('szemely_tetel',pd.DataFrame(psz)),('szervezet',pd.DataFrame(list(ceg.values()))),('csalad',csalad),('kapcsolat',P),
                ('kozjegyzoi_okirat',kj_okirat),('kozjegyzoi_resztvevo',kj_resztvevo),('ingatlan',ingatlan)]:
    df.to_sql(name,con,index=False,if_exists='replace')
    con.execute("INSERT OR REPLACE INTO gpkg_contents(table_name,data_type,identifier,description) VALUES(?,?,?,?)",(name,'attributes',name,''))
con.commit()
for t in ['tetel','szemely','szemely_tetel','szervezet','csalad','kapcsolat']: print(t,con.execute(f'select count(*) from "{t}"').fetchone())
con.execute('CREATE INDEX IF NOT EXISTS ix_k_honnan ON kapcsolat(honnan)'); con.execute('CREATE INDEX IF NOT EXISTS ix_k_hova ON kapcsolat(hova)'); con.execute('CREATE INDEX IF NOT EXISTS ix_st ON szemely_tetel(tetel_id)')
con.commit(); con.close(); print(os.path.getsize(OUT)//1024//1024,'MB')
