# N033w – a honlapon idézett házjegyzéki számok újraszámolása a végleges (N033) állapotból; összevetés az N032-ben közzétettel
import json, csv, numpy as np, math
from scipy.stats import pearsonr
def fl(x):
    try: return float(x)
    except (TypeError, ValueError): return None
def szamok(W):
    s={}
    L=lambda f: json.load(open(W+f))
    a=L('ing/172c_stat.json'); b=L('ing38/173c_stat.json'); c=L('ing31/174d_stat.json'); d=L('ing26/177c_stat.json'); e=L('an207/100b_stat.json')
    s['1926_terkepen']=d['terkepezett']; s['1926_valtas_1926_1933']=d['valt_1926_1933']; s['1926_kapcsolt_1933']=d.get('kapcsolt_1933')
    s['1931_terkepen']=c['terkepezett']; s['1931_tars_pct']=c['tars_pct']; s['1931_ceg_pct']=c['ceg_pct']; s['1931_kozt_pct']=c['kozt_pct']
    s['1942_hazak_terkepen']=a['hazak_terkepen']; s['1942_kapcsolt_1933']=a['kapcsolt_1933']; s['1942_valtas']=a['tulajdonosvaltas_arany']
    s['1942_lift']=a['lift']; s['1942_kozponti_futes']=a['kozponti_futes']; s['1942_uj_epites']=a['uj_epites_1933_utan']; s['1942_berarany']=a['berarany_median']
    s['1942_tipusvaltas']=a['tipusvaltas']; s['1942_valtas_keruletenkent']=a['valtas_keruletenkent']
    s['1938_idozites']={k:b[k] for k in ('valtas','eldontheto','eldonthetetlen','utan_arany','keruletenkent','tipusvaltas','erzekenyseg_valtozatlan')}
    s['1933_tordeltseg_cella_500']=e['haz_500']['tordeltseg_cella']
    n=0; t=0; ha=0
    for r in csv.DictReader(open(W+'csv/048_haztulajdonosok_1933.csv',encoding='utf-8-sig'),delimiter=';'):
        if r['tetel_tipus']!='ingatlan': continue
        t+=1
        if r['lat'] and r['geo_pontossag'] in ('hazszam','hazszam_kozeli'): ha+=1
        ber=(fl(r['amb_pengo']) or 0)+(fl(r['akb_pengo']) or 0); ter=fl(r['terulet_m2'])
        if r['lat'] and r['geo_pontossag']=='hazszam' and ber>0 and ter and ter>=50: n+=1
    s['1933_tetel']=t; s['1933_hazszintu']=ha; s['1933_tordeltseg_hazak']=n
    F=[x['properties'] for x in json.load(open(W+'site/data/racs/haz_500.json'))['features']]
    P=[p for p in F if p.get('fr_tord') is not None]
    tt=np.array([p['fr_tord'] for p in P]); bb=np.array([p['ber'] for p in P],float); ee=np.array([p['em'] if p['em'] is not None else np.nan for p in P]); ok=~np.isnan(ee)
    s['1933_r_berszint']=round(float(pearsonr(tt,bb)[0]),4); s['1933_r_emelet']=round(float(pearsonr(tt[ok],ee[ok])[0]),4)
    o=np.argsort(tt); s['1933_median_ber_legkevesbe_tordelt_50']=float(np.median(bb[o[:50]])); s['1933_median_ber_leginkabb_tordelt_50']=float(np.median(bb[o[-50:]]))
    s['haz_utca']=L('an207/207a_stat.json')
    return s
A=szamok('/home/claude/N032/work/'); B=szamok('/home/claude/N033/haz/work/')
json.dump(dict(N032=A,N033=B),open('/home/claude/N033/N033w_haz_honlapi_szamok.json','w'),ensure_ascii=False,indent=1)
for k in B:
    if A.get(k)!=B[k]: print(k,'|',A.get(k),'→',B[k])
