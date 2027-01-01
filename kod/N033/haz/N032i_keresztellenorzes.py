# N032i – Kereszt-ellenőrzés: a telefonkönyvi hely (P) elfogadása egy második, független hellyel összevetve.
#   T = a biztosan (1:1, helyrajzi szám) kapcsolt 1933-as ház végső helye; R = a jegyzék eddigi (saját geokódolású) helye (csak 1942).
# Próba a kapcsolt házakon (N032 jelentés): 1926/1931-ben P a T-től 97,6/97,8%-ban 200 m-en belül van; 1942-ben csak 92%-ban,
#   de ha P és R egyezik, 99%-ban; ha eltér, csak 32%-ban. Ezért:
#   1926, 1931: P marad; ha a ház biztosan kapcsolt és P a T-től ≥200 m-re van, T (kiegészítő hely).
#   1942: P marad, ha T-vel vagy R-rel egyezik (<200 m); ha biztosan kapcsolt és eltér: T;
#         egyébként (R-től eltér, vagy nincs mivel összevetni) nem kerül házszintű térképre (csak kerületi összesítés), mert P önmagában csak kb. 92%-os.
import pandas as pd, numpy as np, json
O=pd.read_pickle('hazjegyzekek_vegso_hely_h.pkl'); KB=pd.read_pickle('kapcsolatok_N024_biztos.pkl')
H=O[1933].drop_duplicates('haz_id').set_index('haz_id'); ST={}
D=lambda a,b,c,e: np.hypot((a-c)*111320,(b-e)*75300)
for ev in (1926,1931,1942):
    d=O[ev].copy(); k=KB[ev]
    bz=d.haz_id.map(k.biztos).fillna(False).astype(bool); h=d.haz_id.map(k.haz1933).where(bz)
    tla=h.map(H.lat_v); tlo=h.map(H.lon_v)
    P=d.hely_forras.fillna('').str.contains('telefonkönyv')&d.lat_v.notna()
    pT=D(d.lat_v,d.lon_v,tla,tlo); pR=D(d.lat_v,d.lon_v,d.regi_lat,d.regi_lon) if ev==1942 else pd.Series(np.nan,index=d.index)
    okT=pT<200; okR=pR<200
    if ev in (1926,1931):
        csere=P&bz&tla.notna()&~okT; ki=pd.Series(False,index=d.index); ell=P&~csere&bz&tla.notna()
    else:
        van_check=tla.notna()|d.regi_lat.notna()
        jo=P&(okT|okR)
        csere=P&~jo&bz&tla.notna()
        ki=P&~jo&~csere
        ell=jo
    d.loc[csere,'lat_v']=tla[csere]; d.loc[csere,'lon_v']=tlo[csere]; d.loc[csere,'pont_v']=h[csere].map(H.pont_v)
    d.loc[csere,'hely_forras']='kiegészítő: a biztosan kapcsolt 1933-as ház helye (a telefonkönyvi hely ettől ≥200 m-re volt)'
    d.loc[ki,['lat_v','lon_v']]=np.nan; d.loc[ki,'pont_v']=None; d.loc[ki,'hely_forras']='nincs házszintű hely: a telefonkönyvi helyet második forrás nem erősíti meg'
    d['ellenorizve']=np.where(ell|csere,'igen',np.where(P&~ki,'nem','-'))
    ST[ev]=dict(telefonkonyvi_hely=int(P.sum()),ebbol_ellenorizve_egyezik=int(ell.sum()),csere_1933_hazra=int(csere.sum()),
                kimarad=int(ki.sum()),ellenorizetlen_telefonkonyvi=int((P&~ell&~csere&~ki).sum()),terkepen=int(d.lat_v.notna().sum()))
    print(ev,ST[ev]); O[ev]=d
O[1933]['ellenorizve']='-'
pd.to_pickle(O,'hazjegyzekek_vegso_hely_i.pkl'); json.dump(ST,open('N032i_keresztellenorzes_stat.json','w'),ensure_ascii=False,indent=1)
