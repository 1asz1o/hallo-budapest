
# 243 – elemzés: nyári/téli címpárok kötetenként
import pandas as pd, numpy as np, re, math, json
R=r'C:/Users/ffuk/Downloads/AI_BP_TELEFON'
exec(open('nyar_geokod.py',encoding='utf-8').read())
E=pd.read_csv('nyar/ellenorzes_vegleges.csv',sep=';',dtype=str).fillna('')
E=E[~E.tipus2.isin(['duplikatum','egyeb'])].copy()
for side in ('nyar','tel'):
    g=E[side].map(geokod)
    E[side+'_lat']=[x[0] for x in g]; E[side+'_lon']=[x[1] for x in g]; E[side+'_szint']=[x[2] for x in g]; E[side+'_hely']=[x[3] for x in g]
def ker(a):
    m=ROMR.match(str(a)); return m.group(1).upper() if m else ''
E['nyar_ker']=E.nyar.map(ker); E['tel_ker']=E.tel.map(ker)
def hav(a,b,c,d):
    if any(pd.isna(x) for x in (a,b,c,d)): return np.nan
    p=math.pi/180; return 6371*2*math.asin(math.sqrt(math.sin((c-a)*p/2)**2+math.cos(a*p)*math.cos(c*p)*math.sin((d-b)*p/2)**2))
E['tav_km']=[hav(a,b,c,d) for a,b,c,d in zip(E.nyar_lat,E.nyar_lon,E.tel_lat,E.tel_lon)]
BUDA={'I','II','III','XI'}
def zona(r):
    if r.nyar_szint=='nincs' or r.nyar=='' : return 'ismeretlen'
    if r.nyar_ker in BUDA: return 'Budai hegyvidék és Buda (I–III, XI)'
    if r.nyar_ker: return 'Pesti kerület'
    if r.nyar_szint=='varosresz': return 'Elővárosok (mai Budapest)'
    if pd.notna(r.nyar_lat) and abs(r.nyar_lat-46.9)<0.35 and 17.2<r.nyar_lon<18.3: return 'Balaton'
    if pd.notna(r.nyar_lat) and hav(r.nyar_lat,r.nyar_lon,47.4979,19.0402)<=40: return 'Budapest környéke (≤40 km)'
    return 'Távolabb'
E['zona']=[zona(r) for r in E.itertuples()]
E.to_csv('nyar/elemzes_alap.csv',sep=';',index=False,encoding='utf-8')

# --- 1933-as házjegyzék (051_tokearamlas) illesztése a nyári címekhez (házszámszintű pontok, ≤40 m)
V=pd.read_csv(R+'/10_halozat/051_tokearamlas.csv',sep=';',dtype=str,encoding='utf-8-sig')
for c in ['dlat','dlon','olat','olon','ber','tav_km']: V[c]=pd.to_numeric(V[c],errors='coerce')
VA=V[['dlat','dlon']].to_numpy()
def near(lat,lon,maxm=40):
    if pd.isna(lat): return None
    dy=(VA[:,0]-lat)*111195; dx=(VA[:,1]-lon)*111195*math.cos(lat*math.pi/180)
    d=np.hypot(dx,dy); i=int(np.nanargmin(d))
    return (i,float(d[i])) if d[i]<=maxm else None
VILLA={'családi ház','családi villa','villa','bérvilla'}
m=[]
for r in E.itertuples():
    o=dict(v_rend='',v_tipus='',v_tav_m=np.nan,v_tul_tel_m=np.nan)
    if r.nyar_szint=='hazszam' and r.vol in ('1929','1936'):
        h=near(r.nyar_lat,r.nyar_lon)
        if h:
            v=V.iloc[h[0]]; o.update(v_rend=str(v.rendeltetes) if pd.notna(v.rendeltetes) else '', v_tipus=v.tipus, v_tav_m=round(h[1],1))
            if v.tipus=='mashol_bp' and pd.notna(r.tel_lat):
                o['v_tul_tel_m']=round(hav(v.olat,v.olon,r.tel_lat,r.tel_lon)*1000,0)
    m.append(o)
M=pd.DataFrame(m,index=E.index); E=pd.concat([E,M],axis=1)
E.to_csv('nyar/elemzes_alap.csv',sep=';',index=False,encoding='utf-8')
