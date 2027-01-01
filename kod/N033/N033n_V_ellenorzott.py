# N033n – a telefonkönyvi tételek ellenőrzött végleges helye, sorban az N016 rekordtáblához (A) igazítva:
# a honlapi (N033b, ellenőrzött) pont helye; ahol az N030-as áthelyezést az ellenőrzés elvetette, a régi hely és a régi mai utcanév;
# ahol nincs honlapi pont (elvetett új pont vagy hely nélküli tétel), nincs hely.
import json, pandas as pd, numpy as np
A=pd.read_pickle('/home/claude/N016/out_a.pkl'); V=pd.read_pickle('/home/claude/N030/V_telefonkonyv_vegleges_hely.pkl')
O=pd.read_pickle('/home/claude/N031/pontok/mozgatas_elo.pkl')
W='/home/claude/N033/w/site/data/'
G={1906:'068_BPTEL_1906-11',1917:'075_BPTEL_1917',1929:'035_BPTEL_1929-05',1936:'077_BPTEL_1936',1945:'196_BPTEL_1945',1946:'196_BPTEL_1946',1947:'196_BPTEL_1947',1948:'077_BPTEL_1948',1949:'077_BPTEL_1949',1950:'077_BPTEL_1950'}
D=pd.read_csv('/home/claude/N033/N033_potty_ellenorzes.csv',sep=';',dtype=str)
ELVET={(int(e),i) for e,i,m in zip(D.ev,D.id,D.mozgat) if m=='False'}
out=V[['ev','kerulet','mai_utca','lat','lon','pontossag']].copy(); out[['lat','lon']]=np.nan; out['pontossag']=None; out['forras']=None
pos={}   # A.id -> (lon,lat,hpont,mai,forras)
for ev,(j,uj) in O.items():
    S=json.load(open(W+f'elofizetok_{ev}.json')); P={t[9]:t for t in S['tetelek']}
    for r in j.itertuples():
        t=P.get(r.id)
        if t is None: continue
        elv=(ev,r.id) in ELVET
        mai=r.mai_utca_N016 if elv or not isinstance(r.v_mai_utca,str) else r.v_mai_utca
        pos[(ev,r.k)]=(t[0],t[1],t[8],mai,'régi hely (N030 elvetve)' if elv else 'ellenőrzött')
    # új pontok: a geokódolt tábla sora → nyers azonosító
    g=pd.read_csv(f'/home/claude/N016/geo_v2/{G[ev]}_geokodolt_N016.csv',sep=';',dtype=str,low_memory=False); g['i']=range(len(g))
    for t in S['tetelek']:
        sid=t[9].rstrip('u')
        if ev==1929 or sid in j.id.values: continue
        try: k=int(sid.split('-')[-1])
        except: continue
        if k<len(g):
            raw=str(k) if ev in (1906,1917) else g.id.iloc[k]
            pos.setdefault((ev,raw),(t[0],t[1],t[8],None,'új pont (ellenőrzött)'))
    if ev==1929:
        for t in S['tetelek']:
            if (ev,t[9]) not in pos: pos[(ev,t[9])]=(t[0],t[1],t[8],None,'új pont (ellenőrzött)')
keys=list(zip(A.ev,A.id.astype(str)))
for col,ix in (('lon',0),('lat',1)): out[col]=[pos[k][ix] if k in pos else np.nan for k in keys]
out['pontossag']=[('hazszam' if pos[k][2]==1 else 'hazszam_kozeli') if k in pos else None for k in keys]
out['mai_utca']=[(pos[k][3] if pos[k][3] is not None else m) if k in pos else None for k,m in zip(keys,V.mai_utca)]
out['forras']=[pos[k][4] if k in pos else None for k in keys]
out.to_pickle('/home/claude/N033/V_ellenorzott.pkl')
print(out.forras.value_counts(dropna=False).to_dict()); print('hellyel:',out.lat.notna().sum(),'V hellyel:',V.lat.notna().sum())
