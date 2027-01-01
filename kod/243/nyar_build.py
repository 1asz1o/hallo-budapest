
import pandas as pd, re, os, numpy as np, json
R=r'C:\Users\ffuk\Downloads\AI_BP_TELEFON'; G=os.path.join(R,'05_geokodolas','N016_v2')
os.makedirs('nyar', exist_ok=True)
NY=r'\bny[áa]ron\b'; TL=r'\bt[ée]len\b'; NA=r'ny[áa]ri\s*(?:[áa]ll|á\.)'; TA=r't[ée]li\s*[áa]ll'; NL=r'ny[áa]ri\s+lak'; NR=r'nyaral[óo]'
ANY=re.compile('|'.join([NY,TL,NA,TA,NL,NR]),re.I)
def kind(t):
    t=t or ''; return '+'.join(nm for nm,p in [('nyaron',NY),('telen',TL),('nyari_all',NA),('teli_all',TA),('nyari_lak',NL),('nyaralo',NR)] if re.search(p,t,re.I))
def g(x):
    try: return float(x)
    except: return np.nan
rows=[]
SPEC={'1929':('04_adat_ocr/031_BPTEL_1929-05_tetelek_v26.csv','035_BPTEL_1929-05_geokodolt_N016.csv',3,2),
      '1936':('04_adat_ocr/1936/077_tetelek_1936.csv','077_BPTEL_1936_geokodolt_N016.csv',4,2),
      '1947':('04_adat_ocr/1947/196_tetelek_1947.csv','196_BPTEL_1947_geokodolt_N016.csv',4,2),
      '1948':('04_adat_ocr/1948/077_tetelek_1948.csv','077_BPTEL_1948_geokodolt_N016.csv',4,2),
      '1949':('04_adat_ocr/1949/077_tetelek_1949.csv','077_BPTEL_1949_geokodolt_N016.csv',4,2),
      '1950':('04_adat_ocr/1950/077_tetelek_1950.csv','077_BPTEL_1950_geokodolt_N016.csv',4,2)}
for vol,(tf,gf,ncol,sc) in SPEC.items():
    t=pd.read_csv(os.path.join(R,tf),sep=';',dtype=str,encoding='utf-8-sig')
    ge=pd.read_csv(os.path.join(G,gf),sep=';',dtype=str,encoding='utf-8-sig')
    ge['LAT']=ge['lat_N016'].map(g).fillna(ge[[c for c in ['geo_lat','lat'] if c in ge][0]].map(g))
    ge['LON']=ge['lon_N016'].map(g).fillna(ge[[c for c in ['geo_lon','lon'] if c in ge][0]].map(g))
    gi=ge.drop_duplicates('id').set_index('id')[['LAT','LON']].to_dict('index')
    if 'y' not in t: t['y']=t['id'].str.split('-').str[3]
    t['szulo']=t['szulo'].fillna('')
    kids={k:v for k,v in t[t.szulo!=''].groupby('szulo')}
    main=t[t.szulo=='']
    sel=main[main['raw'].fillna('').str.contains(ANY)]
    for r in sel.itertuples():
        ch=kids.get(r.id)
        s=None
        if ch is not None:
            sch=ch[ch.jelleg.fillna('').str.contains(NY,case=False)]
            if len(sch): s=sch.iloc[0]
        S=lambda c: None if s is None else s[c]
        so=str(getattr(r,'sorok','3'))
        rows.append(dict(vol=vol,id=r.id,page=int(r.page),col=int(r.col),y=float(r.y),ncol=ncol,scale=sc,sorok=int(so) if so.isdigit() else 3,
            tipus=r.type,kind=kind(r.raw),nev=r.nev,jelleg=r.jelleg,raw=r.raw,
            tel_ker=r.kerulet,tel_utca=r.utca,tel_hsz=r.hazszam,tel_telep=r.telepules,
            nyar_id=S('id'),nyar_ker=S('kerulet'),nyar_utca=S('utca'),nyar_hsz=S('hazszam'),nyar_telep=S('telepules'),
            tel_lat=gi.get(r.id,{}).get('LAT'),tel_lon=gi.get(r.id,{}).get('LON'),
            nyar_lat=None if s is None else gi.get(s['id'],{}).get('LAT'),nyar_lon=None if s is None else gi.get(s['id'],{}).get('LON')))
for vol,tf,gf,ncol in [('1906','04_adat_ocr/1906/066_tetelek_1906.csv','068_BPTEL_1906-11_geokodolt_N016.csv',1),('1917','04_adat_ocr/1917/074_tetelek_1917.csv','075_BPTEL_1917_geokodolt_N016.csv',2)]:
    t=pd.read_csv(os.path.join(R,tf),sep=';',dtype=str,encoding='utf-8-sig')
    ge=pd.read_csv(os.path.join(G,gf),sep=';',dtype=str,encoding='utf-8-sig')
    assert len(t)==len(ge)
    LAT=ge['lat_N016'].map(g).fillna(ge['lat'].map(g)); LON=ge['lon_N016'].map(g).fillna(ge['lon'].map(g))
    hs=t['hasab'] if 'hasab' in t else pd.Series(['1']*len(t))
    for i,r in enumerate(t.itertuples()):
        if not isinstance(r.nyers,str) or not ANY.search(r.nyers): continue
        rows.append(dict(vol=vol,id=f'{vol}-{int(r.oldal):04d}-{hs.iloc[i]}-{i:05d}',page=int(r.oldal),col=int(hs.iloc[i]),y=float(r.y),ncol=ncol,scale=0,sorok=3,
            tipus='fo',kind=kind(r.nyers),nev=r.teljes_nev,jelleg='',raw=r.nyers,tel_ker=r.kerulet,tel_utca=r.cim,tel_hsz='',tel_telep='Budapest',
            tel_lat=LAT.iloc[i],tel_lon=LON.iloc[i],sor=i))
C=pd.DataFrame(rows)
C.to_csv('nyar/jeloltek.csv',sep=';',index=False,encoding='utf-8')
print(len(C)); print(C.groupby('vol').size().to_dict())
print(C.groupby('vol').kind.value_counts().unstack(fill_value=0))
print('nyári al-sorral:',C.nyar_id.notna().groupby(C.vol).sum().to_dict())
