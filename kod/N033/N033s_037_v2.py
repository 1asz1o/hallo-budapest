# N033s – az 1929-es szaknévsori tételek (037) helye a végleges 1929-es pontokból (v2 tábla újraépítése)
# Szabály: ha a tétel kapcsolt betűrendes tétele (kapcs_id) a végleges 1929-es pontfájlban van, annak helye (geo_forras = kapcsolt_tetel);
#   ha a kapcsolt pont az N033r-ben lekerült (városterületen kívül volt, megbízható helye nincs), a tételnek sincs helye;
#   egyébként az eredeti (037) hely marad, de régi városi kerületű címnél csak a városterületen belül (N032a csatolt()).
# Bemenet: 037_BPTEL_1929_szaknevsor_tetelek.csv (eredeti, csak olvasva), w/site/data/elofizetok_1929.json, N033r napló.
import os, json, pandas as pd, numpy as np
os.chdir('/home/claude/N033/haz'); exec(open('N032a_legkozelebbi_telefonkonyv.py').read())
a=pd.read_csv('/tmp/o37/037_BPTEL_1929_szaknevsor_tetelek.csv',sep=';',dtype=str)
S=json.load(open('/home/claude/N033/w/site/data/elofizetok_1929.json')); P={t[9]:t for t in S['tetelek']}
L=pd.read_csv('/home/claude/N033/N033r_bekebelezett_naplo.csv',sep=';',dtype=str)
TOR=set(L[(L.ev=='1929')&~L.eredmeny.str.startswith('áthelyezve')].id)
b=a.copy(); st={'kapcsolt_pont':0,'torolve_N033r':0,'eredeti_marad':0,'eredeti_varoson_kivul':0}
ROMS={'I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV'}
for i,k in zip(b.index,b.kapcs_id):
    if isinstance(k,str) and k in P:
        t=P[k]; b.at[i,'geo_lat']=str(t[1]); b.at[i,'geo_lon']=str(t[0]); b.at[i,'geo_forras']='kapcsolt_tetel'; st['kapcsolt_pont']+=1
    elif isinstance(k,str) and k in TOR:
        for c in ('geo_lat','geo_lon','geo_pontossag','geo_kerulet'): b.at[i,c]=np.nan
        b.at[i,'geo_forras']='N033r: a kapcsolt pont városterületen kívül volt, helye törölve'; st['torolve_N033r']+=1
    elif isinstance(b.at[i,'geo_lat'],str):
        if b.at[i,'kerulet'] in ROMS and csatolt(float(b.at[i,'geo_lat']),float(b.at[i,'geo_lon']),1929):
            for c in ('geo_lat','geo_lon','geo_pontossag','geo_kerulet'): b.at[i,c]=np.nan
            b.at[i,'geo_forras']='N033s: az eredeti hely városterületen kívül volt, törölve'; st['eredeti_varoson_kivul']+=1
        else: st['eredeti_marad']+=1
b.to_csv('/home/claude/N033/N033_037_BPTEL_1929_szaknevsor_tetelek_v2.csv',sep=';',index=False,encoding='utf-8-sig')
st['helyen']=int(b.geo_lat.notna().sum()); st['helyen_037']=int(a.geo_lat.notna().sum())
json.dump(st,open('/home/claude/N033/N033s_stat.json','w'),ensure_ascii=False,indent=1); print(st)
