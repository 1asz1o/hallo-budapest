# N033t – a Bűnös város fül adatfájljai az új (N033q) helyekből:
#   data/bunos_varos.json   – a B004 logikájával (változatlan), az N033_B003_ugy_szemely_geo.csv-ből
#   data/bunos_kapcs.json, data/bunos_keruleti.json (1890–1927) – a B013 logikájával; a párosítás (B011) az új helyekkel újrafuttatva (b011_uj),
#     a cégjegyzői egyezés (B012) változatlan
#   data/bunos_keruleti.json 1928–1944, 1945–1949 – a B019 logikájával; a népesség-nevezők az élő fájlból (a B019 kimenete:
#     [vádlott, népesség, ezrelék]; a népesség a 1930-as/1941-es, ill. 1949-es becslés, kerekítve)
import csv, json, collections, subprocess, sys, os
B='/home/claude/N033/bfl/'; W='/home/claude/N033/w/site/data/'; K='/mnt/user-data/uploads/AI_BP_TELEFON/03_kod/'
SRC=B+'N033_B003_ugy_szemely_geo.csv'
# 1) bunos_varos.json (B004)
s=open(K+'B004_bunos_varos_adat.py').read()
s=s.replace("SRC = '/home/claude/bunugy/out'","SRC = '"+B+"'").replace("open(f'{SRC}/B003_ugy.csv'","open('"+B+"in/B003_ugy.csv'")
s=s.replace("open(f'{SRC}/B003_ugy_szemely_geo.csv'","open('"+SRC+"'").replace("open('bunos_varos.json', 'w'","open('"+W+"bunos_varos.json', 'w'")
exec(compile(s,'B004 (N033t)','exec'),{'__name__':'__b004__'})
# 2) bunos_kapcs.json + bunos_keruleti.json 1890–1927 (B013)
ELO=json.load(open('/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/bunos_keruleti.json'))
r=subprocess.run(['python3',K+'B013_adat.py',SRC,B+'b011_uj/B011_parositasok.csv','/mnt/user-data/uploads/AI_BP_TELEFON/23_bunugy/B012/B012_elit_vadlottak.csv',
                  '/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/keruletek_1929_becsult.json',W],capture_output=True,text=True)
print(r.stdout[-1500:], r.stderr[-1500:])
# 3) 1928–1949 (B019), nevezők az élő fájlból
from shapely.geometry import shape, Point
R=json.load(open(W+'bunos_keruleti.json'))
ROM=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV']
poly=[(f['properties']['kerulet'],shape(f['geometry'])) for f in json.load(open('/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/keruletek_1945.json'))['features']]
DEN={s:{k:ELO['szeletek'][s]['ker'][k][1] for k in ROM} for s in ('1928–1944','1945–1949')}
cnt={s:collections.Counter() for s in DEN}; mod=collections.Counter()
for r in csv.DictReader(open(SRC,encoding='utf-8-sig')):
    if r['bp']!='1' or not r['ev'].isdigit() or not r['szerep'].startswith('vádlott'): continue
    e=int(r['ev']); s='1928–1944' if 1928<=e<=1944 else '1945–1949' if 1945<=e<=1949 else None
    if not s: continue
    k=None
    try: kk=int(float(r['kerulet']))
    except ValueError: kk=None
    if kk and e>=1930 and 1<=kk<=14: k=ROM[kk-1]; mod['cimben']+=1
    elif r['lat']:
        pt=Point(float(r['lon']),float(r['lat'])); k=next((q for q,g in poly if g.contains(pt)),None); mod['poligon']+=k is not None
    if k: cnt[s][k]+=1
for s,d in DEN.items():
    R['szeletek'][s]=dict(nep_ev=ELO['szeletek'][s]['nep_ev'],k14=1,ker={k:[cnt[s][k],d[k],round(1000*cnt[s][k]/d[k],2)] for k in ROM})
R['forras14']=ELO.get('forras14')
json.dump(R,open(W+'bunos_keruleti.json','w'),ensure_ascii=False,separators=(',',':'))
print(mod)
# összevetés az élő fájllal
for s in R['szeletek']:
    a=ELO['szeletek'][s]['ker']; b=R['szeletek'][s]['ker']
    d={k:(a[k][0],b[k][0]) for k in b if a.get(k) and a[k][0]!=b[k][0]}
    print(s, 'eltérő kerület:', d)
