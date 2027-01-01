# N033p – A házjegyzékek helyének forrása tételenként (az N032 jelentés 3. táblája), a végső (kereszt-ellenőrzött) állapotból.
import pandas as pd, json, sys, re
B=sys.argv[1] if len(sys.argv)>1 else '/home/claude/N033/haz/'
O=pd.read_pickle(B+'hazjegyzekek_vegso_hely_i.pkl'); ST={}
def kat(s):
    s=s if isinstance(s,str) else ''
    if not s: return 'nincs_hely'
    if 'nincs házszintű' in s: return 'nincs_hazszintu'
    if 'kapcsolt 1933' in s: return 'kieg_1933_haz'
    if 'eddigi helye' in s: return 'kieg_eddigi'
    if 'azonos cím' in s: return 'tk_azonos_cim'
    if 'mai címpont' in s: return 'tk_utca_mai_cimpont'
    return 'egyeb:'+s[:60]
for ev in (1926,1931,1933,1942):
    d=O[ev]; k=d.hely_forras.map(kat)
    v=k.value_counts().to_dict()
    jav=d.get('utca_javitott')
    if jav is not None:
        v['ebbol_javitott_utcanevvel']=int((jav.fillna(False).astype(bool)&k.str.startswith('tk_')).sum())
    v['terkepen']=int(d.lat_v.notna().sum()); v['tetel']=len(d)
    ST[ev]={a:int(b) for a,b in v.items()}; print(ev,ST[ev])
json.dump(ST,open(B+'N033_hely_forras_tabla.json','w'),ensure_ascii=False,indent=1)
