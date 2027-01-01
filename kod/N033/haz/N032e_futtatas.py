# N032e – a rétegszkriptek futtatása az új bemenetekkel (útvonal-cserével, a mutatók logikája változatlan;
# az 1926-os rétegben a térképre most minden helyhez jutott tétel kerül, a tulajdonosváltás pedig csak a biztos 1933-as kapcsolatú tételeken számol)
import os, shutil, subprocess, json
W='/home/claude/N033/haz/work/'; I='/mnt/user-data/uploads/AI_BP_TELEFON/12_ingatlan_cimtar/'; K='/mnt/user-data/uploads/AI_BP_TELEFON/03_kod/'
shutil.copy('/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/utcak_1929.json',W+'site/data/utcak_1929.json')
def masol(src,dst,csere=()):
    s=open(src).read()
    for a,b in csere:
        assert a in s,(src,a[:70]); s=s.replace(a,b)
    s=s.replace('/home/claude/work/',W); open(dst,'w').write(s)
# 100 (B rész: 1933)
s=open(K+'100_racs.py').read()
s=s.replace("/mnt/user-data/outputs/AI_BP_TELEFON/12_ingatlan_cimtar/048_haztulajdonosok_1933.csv",W+'csv/048_haztulajdonosok_1933.csv').replace('/home/claude/work/',W)
open(W+'code/100_racs.py','w').write(s)
b=s.split('# ---------- A)')[0]+'stat = {}\n'+s.split('# ---------- B) háztulajdon 1933 ----------')[1]
b=b.replace("json.dump(stat, open(OUT + '../racs_stat.json', 'w'), ensure_ascii=False, indent=1, default=str)","json.dump(stat, open('"+W+"an207/100b_stat.json','w'), ensure_ascii=False, indent=1, default=str)")
open(W+'code/100b.py','w').write(b)
masol(I+'172c_ingatlan1942_racs.py',W+'ing/172c_ingatlan1942_racs.py')
masol(I+'173c_idozites_racs.py',W+'ing38/173c_idozites_racs.py')
masol(I+'173b_tulajdonosvaltas_idozites.py',W+'ing38/173b_tulajdonosvaltas_idozites.py')
masol(I+'174d_racs1931.py',W+'ing31/174d_racs1931.py')
masol(I+'177c_racs1926.py',W+'ing26/177c_racs1926.py',[
 ("D = [e for e in json.load(open('/home/claude/work/ing26/ing1926_kapcs.json')) if e.get('biztos33') and e.get('lat')]",
  "D = [e for e in json.load(open('/home/claude/work/ing26/ing1926_kapcs.json')) if e.get('lat')]   # N032: minden helyhez jutott tétel"),
 ("    e['_v'] = tv({'tulajdonos_nev': e['tulajdonos_nev'], 'tulajdonos_tipus': TIPX.get(e['tulajdonos_tipus'], 'maganszemely')}, A[e['haz1933']])",
  "    e['_v'] = tv({'tulajdonos_nev': e['tulajdonos_nev'], 'tulajdonos_tipus': TIPX.get(e['tulajdonos_tipus'], 'maganszemely')}, A[e['haz1933']]) if e.get('biztos33') and e.get('haz1933') in A else None"),
 ("v26=round(100 * sum(e['_v'] for e in R) / n, 1), m=m)",
  "m=m)\n        _L = [e['_v'] for e in R if e['_v'] is not None]\n        if len(_L) >= 5: p['v26'] = round(100 * sum(_L) / len(_L), 1)"),
 ("st['valt_1926_1933'] = round(100 * sum(e['_v'] for e in D) / len(D), 1)",
  "_L = [e['_v'] for e in D if e['_v'] is not None]; st['valt_1926_1933'] = round(100 * sum(_L) / len(_L), 1); st['kapcsolt_1933'] = len(_L)")])
s=open(K+'207/207a_haz_utca.py').read()
s=s.replace("W = '/home/claude/work/'","W = '"+W+"'").replace('/home/claude/work/',W)
open(W+'code/207a_haz_utca.py','w').write(s)
for f in ['code/100b.py','ing/172c_ingatlan1942_racs.py','ing38/173c_idozites_racs.py','ing31/174d_racs1931.py','ing26/177c_racs1926.py','code/207a_haz_utca.py']:
    r=subprocess.run(['python3',W+f],capture_output=True,text=True,cwd=W)
    print('==',f,r.returncode); print((r.stdout[-700:] if r.returncode==0 else r.stderr[-1500:]))
