# N031h – a pöttyök és a végleges (N030) helyek összevetése: mozgatás, törlendő, új pont
import pandas as pd, numpy as np
V=pd.read_pickle('/home/claude/N030/V_telefonkonyv_vegleges_hely.pkl')
A=pd.read_pickle('/home/claude/N016/out_a.pkl')
V['tel']=A.tel.values; V['nev_a']=A.nev.values
R=pd.read_pickle('pontok/parositas_nyers.pkl')
def tav(lat1,lon1,lat2,lon2):
    return np.hypot((lat1-lat2)*111320,(lon1-lon2)*111320*np.cos(np.radians(47.5)))
OUT={}
for ev,m in R.items():
    v=V[V.ev==ev].copy(); v['occ']=v.groupby('id').cumcount()
    key='id' if ev==1929 else ('i' if ev in (1906,1917) else 'id_g')
    m=m.copy(); m['k']=m[key].astype(str)
    m['occ']=m.groupby('k').cumcount()
    vv=v.rename(columns={c:'v_'+c for c in v.columns if c not in ('id','occ')}).rename(columns={'id':'k'})
    j=m.merge(vv,on=['k','occ'],how='left').drop_duplicates('id')
    j['d']=tav(j.lat,j.lon,j.v_lat,j.v_lon)
    van=j.v_lat.notna(); nincsV=j.v_pontossag.isna()
    stat=dict(pont=len(j),nincs_V_ben=int(nincsV.sum()),V_szerint_nincs_hely=int((~nincsV&~van).sum()),
              helyben_maradt=int((van&(j.d<5)).sum()),mozog_5_50m=int((van&(j.d>=5)&(j.d<50)).sum()),
              mozog_50_500m=int((van&(j.d>=50)&(j.d<500)).sum()),mozog_500m_felett=int((van&(j.d>=500)).sum()))
    uj=v[v.lat.notna() & ~v.set_index(['id','occ']).index.isin(list(zip(m.k,m.occ)))]
    stat['uj_pont']=len(uj)
    print(ev,stat)
    OUT[ev]=(j,uj)
pd.to_pickle(OUT,'pontok/mozgatas_elo.pkl')
