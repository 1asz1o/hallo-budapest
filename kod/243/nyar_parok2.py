
import pandas as pd, re, os, numpy as np, unicodedata
R=r'C:\Users\ffuk\Downloads\AI_BP_TELEFON'; G=os.path.join(R,'05_geokodolas','N016_v2')
def sa(s): return ''.join(c for c in unicodedata.normalize('NFD',str(s)) if unicodedata.category(c)!='Mn')
def nkey(n):
    n=re.split(r'\(|,|\bny[áa]ri\b|\bt[ée]li\b|\bnyaral|\blak[áa]sa|\bny[áa]ron\b',str(n),flags=re.I)[0]
    t=[x for x in re.sub(r'[^a-z ]',' ',sa(n.lower())).split() if x not in ('dr','ozv','ifj','id','br','grof','baro')]
    return ' '.join(t[:2]) if len(t)>=2 else None
def g(x):
    try: return float(x)
    except: return np.nan
C=pd.read_csv('nyar/olvasat_adat_v2.csv',sep=';',dtype=str)
C['sor']=pd.to_numeric(C['sor'],errors='coerce')
pairs=[]
VOL={'1906':('04_adat_ocr/1906/066_tetelek_1906.csv','068_BPTEL_1906-11_geokodolt_N016.csv','teljes_nev','kerulet','cim',None),
     '1917':('04_adat_ocr/1917/074_tetelek_1917.csv','075_BPTEL_1917_geokodolt_N016.csv','teljes_nev','kerulet','cim',None)}
for vol,(tf,gf,nc,kc,cc,_) in VOL.items():
    t=pd.read_csv(os.path.join(R,tf),sep=';',dtype=str,encoding='utf-8-sig'); ge=pd.read_csv(os.path.join(G,gf),sep=';',dtype=str,encoding='utf-8-sig')
    t['LAT']=ge['lat_N016'].map(g).fillna(ge['lat'].map(g)).values; t['LON']=ge['lon_N016'].map(g).fillna(ge['lon'].map(g)).values
    t['k']=t[nc].map(nkey)
    sub=C[(C.vol==vol)&C.tipus2.isin(['nyari_tetel','teli_tetel'])]
    for r in sub.itertuples():
        i=int(r.sor); k=nkey(r.nev)
        if not k: pairs.append((r.id,None,None,None,None,'nincs_nev')); continue
        win=t.iloc[max(0,i-25):i+26]
        cand=win[(win.k==k)&(win.index!=i)]
        cand=cand[~cand[nc].fillna('').str.contains(r'ny[áa]ri\s*[áa]ll|t[ée]li\s*[áa]ll|nyaral|ny[áa]ri\s+lak',case=False)]
        if len(cand)==0: pairs.append((r.id,None,None,None,None,'nincs_par')); continue
        c=cand.iloc[(cand.index.to_series()-i).abs().argsort().iloc[0]]
        nadr=cand[cc].fillna('').str.replace(r'\W','',regex=True).nunique(); dd=abs(c.name-i)
        pairs.append((r.id,f"{c[kc] or ''} {c[cc] or ''}".strip(),c['LAT'],c['LON'],c[nc],'par' if (nadr==1 or dd<=2) else 'par_bizonytalan'))
# 1936 és 1929: önálló nyári tétel párja a névsorban (szomszédos fő-tétel azonos névvel)
for vol,tf,gf in [('1936','04_adat_ocr/1936/077_tetelek_1936.csv','077_BPTEL_1936_geokodolt_N016.csv'),('1929','04_adat_ocr/031_BPTEL_1929-05_tetelek_v26.csv','035_BPTEL_1929-05_geokodolt_N016.csv')]:
    t=pd.read_csv(os.path.join(R,tf),sep=';',dtype=str,encoding='utf-8-sig'); ge=pd.read_csv(os.path.join(G,gf),sep=';',dtype=str,encoding='utf-8-sig')
    ge['LAT']=ge['lat_N016'].map(g).fillna(ge[[c for c in ['geo_lat','lat'] if c in ge][0]].map(g)); ge['LON']=ge['lon_N016'].map(g).fillna(ge[[c for c in ['geo_lon','lon'] if c in ge][0]].map(g))
    gi=ge.drop_duplicates('id').set_index('id')[['LAT','LON']]
    t=t[t.szulo.isna()].reset_index(drop=True); t['k']=t.nev.map(nkey); pos={v:i for i,v in enumerate(t.id)}
    sub=C[(C.vol==vol)&C.tipus2.isin(['nyari_tetel','teli_tetel'])]
    for r in sub.itertuples():
        k=nkey(r.nev) if isinstance(r.nev,str) else None
        if r.id not in pos or not k: pairs.append((r.id,None,None,None,None,'nincs_nev')); continue
        i=pos[r.id]; win=t.iloc[max(0,i-25):i+26]
        cand=win[(win.k==k)&(win.index!=i)]
        cand=cand[~cand.raw.fillna('').str.contains(r'ny[áa]ri\s*(?:[áa]ll|á\.)|t[ée]li\s*[áa]ll|nyaral|ny[áa]ri\s+lak',case=False)]
        if len(cand)==0: pairs.append((r.id,None,None,None,None,'nincs_par')); continue
        c=cand.iloc[(cand.index.to_series()-i).abs().argsort().iloc[0]]
        ll=gi.loc[c['id']] if c['id'] in gi.index else pd.Series({'LAT':np.nan,'LON':np.nan})
        nadr=(cand.utca.fillna('')+cand.hazszam.fillna('')).nunique(); dd=abs(c.name-i)
        pairs.append((r.id,' '.join(str(x) for x in [c['kerulet'],c['utca'],c['hazszam']] if isinstance(x,str)),ll['LAT'],ll['LON'],c['nev'],'par' if (nadr==1 or dd<=2) else 'par_bizonytalan'))
PR=pd.DataFrame(pairs,columns=['id','par_cim','par_lat','par_lon','par_nev','par_status'])
PR.to_csv('nyar/allomas_parok_v2.csv',sep=';',index=False,encoding='utf-8')
print(PR.par_status.value_counts().to_dict()); print(PR.merge(C[['id','vol','tipus2']],on='id').groupby(['vol','tipus2','par_status']).size())
print(PR[PR.par_status=='par'].head(8).to_string())
