# 083 – bérszint-tördeltség (lakásár-heterogenitás) 1933: cellánkénti szóródás, keveredés és szomszédsági kontraszt
# Bemenet: 048_haztulajdonosok_1933.csv (tételes, nem nyilvános); kimenet: összesítő mutatók a 500 m-es háztulajdon-cellákba
import csv, json, math, collections, numpy as np
from scipy.spatial import cKDTree
SRC='/mnt/user-data/outputs/AI_BP_TELEFON/12_ingatlan_cimtar/048_haztulajdonosok_1933.csv'
GJ='/home/claude/work/site/data/haztulajdon_1933_500m.json'
R=[]
for r in csv.DictReader(open(SRC,encoding='utf-8-sig'),delimiter=';'):
    if r['tetel_tipus']!='ingatlan' or not r['lat'] or r['geo_pontossag']!='hazszam': continue
    try:
        ber=float(r['amb_pengo'] or 0)+float(r['akb_pengo'] or 0); t=float(r['terulet_m2']); em=float(r['emelet'] or 0)
    except ValueError: continue
    if ber<=0 or t<50: continue
    R.append((float(r['lon']),float(r['lat']),math.log(ber/(t*(em+1))),r['kerulet'],r['utca']))   # bérsűrűség: P / (telek m² × szintszám)
X=np.array([[(a[0]-19.05)*75300,(a[1]-47.5)*111320] for a in R]); V=np.array([a[2] for a in R])
Q=np.quantile(V,[.2,.4,.6,.8]); kv=np.searchsorted(Q,V)                  # városi ötödök
T=cKDTree(X); nb=T.query(X,k=4)[1][:,1:]; dd=T.query(X,k=4)[0][:,1:]     # 3 legközelebbi szomszéd
kontr=np.array([np.mean([abs(V[i]-V[j]) for j,d in zip(nb[i],dd[i]) if d<80] or [np.nan]) for i in range(len(V))])
def gini(x):
    x=np.sort(np.exp(x)); n=len(x); return (2*np.arange(1,n+1)-n-1).dot(x)/(n*x.sum())
G=json.load(open(GJ)); out=collections.Counter()
for f in G['features']:
    cs=f['geometry']['coordinates'][0]; lo=[c[0] for c in cs]; la=[c[1] for c in cs]
    m=[i for i,a in enumerate(R) if min(lo)<=a[0]<max(lo) and min(la)<=a[1]<max(la)]
    p=f['properties']
    for k in ('fr_gini','fr_kev','fr_kontr','fr_tord','fr_n'): p.pop(k,None)
    if len(m)<15: continue
    v=V[m]; c=np.bincount(kv[m],minlength=5)/len(m); H=-sum(x*math.log(x) for x in c if x>0)/math.log(5)
    kk=kontr[m]; kk=kk[~np.isnan(kk)]; sd=v.std()
    p['fr_n']=len(m); p['fr_gini']=round(float(gini(v)),3); p['fr_kev']=round(float(H),3)
    p['fr_kontr']=round(float(kk.mean()),3) if len(kk)>=10 else None
    p['fr_tord']=round(float(kk.mean()/(sd*2/math.sqrt(math.pi))),3) if len(kk)>=10 and sd>0 else None   # 1 ≈ véletlen keveredés, <1 egynemű foltok
    out['cella']+=1
json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
P=[f['properties'] for f in G['features'] if 'fr_gini' in f['properties']]
for k in ('fr_gini','fr_kev','fr_kontr','fr_tord'):
    x=[q[k] for q in P if q.get(k) is not None]; print(k,len(x),np.round(np.quantile(x,[0,.1,.25,.5,.75,.9,1]),3))
print(len(R),'ingatlan;',out)
