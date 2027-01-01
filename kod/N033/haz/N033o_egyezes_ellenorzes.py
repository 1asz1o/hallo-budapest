# N033o – A telefonkönyvi hely (P) független ellenőrzése a biztosan kapcsolt 1933-as ház helyével (T) és 1942-ben a jegyzék saját korábbi helyével (R).
#   Bemenet: a kereszt-ellenőrzés előtti állapot (hazjegyzekek_vegso_hely_h.pkl) és az N024 biztos kapcsolatai.
#   Ugyanazt méri, mint az N032 jelentés 4b) táblája (N032_egyezes_1933_hazzal.json), most az ellenőrzött (N033b) telefonkönyvi helyekkel.
import pandas as pd, numpy as np, json, sys
B=sys.argv[1] if len(sys.argv)>1 else '/home/claude/N033/haz/'
O=pd.read_pickle(B+'hazjegyzekek_vegso_hely_h.pkl'); KB=pd.read_pickle(B+'kapcsolatok_N024_biztos.pkl')
H=O[1933].drop_duplicates('haz_id').set_index('haz_id')
D=lambda a,b,c,e: np.hypot((a-c)*111320,(b-e)*75300)
ST={}
for ev in (1926,1931,1942):
    d=O[ev]; k=KB[ev]
    bz=d.haz_id.map(k.biztos).fillna(False).astype(bool); h=d.haz_id.map(k.haz1933).where(bz)
    tla=h.map(H.lat_v); tlo=h.map(H.lon_v)
    P=d.hely_forras.fillna('').str.contains('telefonkönyv')&d.lat_v.notna()&tla.notna()
    pT=D(d.lat_v,d.lon_v,tla,tlo)[P]
    s=dict(n_uj=int(P.sum()),uj_50m=round(float((pT<50).mean()),3),uj_200m=round(float((pT<200).mean()),3))
    R=d.regi_lat.notna()&tla.notna()&bz
    rT=D(d.regi_lat,d.regi_lon,tla,tlo)[R]
    s.update(n_regi=int(R.sum()),regi_50m=round(float((rT<50).mean()),3),regi_200m=round(float((rT<200).mean()),3))
    if ev==1942:
        PR=P&d.regi_lat.notna(); pr=D(d.lat_v,d.lon_v,d.regi_lat,d.regi_lon)
        egy=PR&(pr<200); elt=PR&(pr>=200)
        dT=D(d.lat_v,d.lon_v,tla,tlo)
        s.update(PR_egyezik_n=int(egy.sum()),PR_egyezik_T200=round(float((dT[egy]<200).mean()),3),
                 PR_elter_n=int(elt.sum()),PR_elter_T200=round(float((dT[elt]<200).mean()),3))
        csakR=~(d.hely_forras.fillna('').str.contains('telefonkönyv')&d.lat_v.notna())&d.regi_lat.notna()&tla.notna()
        s.update(csakR_n=int(csakR.sum()),csakR_T200=round(float((D(d.regi_lat,d.regi_lon,tla,tlo)[csakR]<200).mean()),3))
    ST[ev]=s; print(ev,s)
json.dump(ST,open(B+'N033_egyezes_1933_hazzal.json','w'),ensure_ascii=False,indent=1)
