# 226 – a peremvárosi (1931) adat besorolásának igazítása a budapesti 21 ágazathoz; cellák, övezettípus, Gi* újraszámolva
import json, re, collections, numpy as np
SRV='/home/claude/fs/srv/data/'
PC=json.load(open(SRV+'peremvarosok_1931_cimtar.json')); OLD=PC['agazatok']
if 'Jog, közigazgatás, hatóság' in OLD: raise SystemExit('már átalakítva')
BUD=json.load(open(SRV+'elofizetok_1929.json'))['agazatok']; BI={a:i for i,a in enumerate(BUD)}
R=[(r'villany|rádió|akkumul','Elektromos ipar, rádió, telefon'),
 (r'tanító|tanár|hit ?oktató|zeneokt|zeneiskol|tánctanít|lelkész|szobrász|iparművész|kölcsönkönyvtár','Oktatás, kultúra, egyház, egyesület'),
 (r'elnök|megalapító','Oktatás, kultúra, egyház, egyesület'),
 (r'végrehajtó|telekkönyv|képvi ?selő|tisztviselő|segédtiszt|rendifőnök','Jog, közigazgatás, hatóság'),
 (r'főorvos|szülésznő|orvosi|látszerész','Egészségügy'),
 (r'drogéria|hrogéria','Vegyipar, olaj, festék'),
 (r'^vegytisztít','Személyi szolgáltatás'), (r'jelmezkölcsön','Személyi szolgáltatás'),
 (r'zálogház','Pénzügy, bank, biztosítás'), (r'tolmács','Mérnöki, műszaki és üzleti szolgáltatás'),
 (r'lóhús|mézeskalács|tejszállító','Élelmiszeripar és -kereskedelem'),
 (r'malomberendez|varrógép|orgonaépít|vésnök|késműves|géplakatos|vasesztergály|rézművesek, fémöntők','Gép-, vas- és fémipar'),
 (r'kocsigyárt|hajóác|hajóépít','Közlekedés, jármű, szállítás'),
 (r'szobafestők, mázol|parkett|keramikus','Építőipar, építőanyag'),
 (r'dobozgyárt|cég.?és cimfest','Papír, nyomda, sajtó, könyv'),
 (r'szálloda','Vendéglátás, szálloda, szórakozás'), (r'szitás|intarzia','Fa- és bútoripar'),
 (r'kaptafa','Bőr- és cipőipar'), (r'gyepmester','Személyi szolgáltatás')]
UNK=r'^(üzletvezetők?|üzemvezetők|cégvezető|igazgató(nő|ja)?|vezetője|tulajdonosok?|társtulajdonos( testvére)?|fióktelep|fővigyázók|kezelők|beosztottak|ellenőrök?|pénztáros|főszerelő|cégtulajdonosok|irodatiszt|fióküzlete?)$'
def newag(rov,old):
    r=(rov or '').lower()
    for pat,t in R:
        if re.search(pat,r): return t
    if re.search(UNK,r) or old=='egyéb (testület, tisztség)': return 'Besorolatlan'
    return old
new=[newag(t[3],OLD[t[5]] if t[5] is not None and t[5]>=0 else 'Besorolatlan') for t in PC['tetelek']]
PC2=dict(PC); PC2['agazatok']=BUD; PC2['tetelek']=[t[:5]+[BI[new[i]]]+t[6:] for i,t in enumerate(PC['tetelek'])]
P2=json.load(open(SRV+'peremvarosok_1931_200.json'))
f0=P2['features'][0]; g=f0['geometry']['coordinates'][0]; L0,B0=g[0]; dx=g[1][0]-g[0][0]; dy=g[2][1]-g[1][1]
ij=lambda lon,lat:(int(np.floor((lon-L0)/dx+1e-9)),int(np.floor((lat-B0)/dy+1e-9)))
old={}
for f in P2['features']:
    c=f['geometry']['coordinates'][0][0]; old[(round((c[0]-L0)/dx),round((c[1]-B0)/dy))]=f
cells=collections.defaultdict(list)
for t in PC2['tetelek']:
    if t[0] is not None: cells[ij(t[0],t[1])].append(t)
feats=[]; nid=max(f['id'] for f in P2['features'])+1
for k in sorted(cells):
    L=cells[k]; prof=collections.Counter(BUD[t[5]] for t in L if BUD[t[5]]!='Besorolatlan'); n=sum(prof.values())
    if n<10: continue
    tel=collections.Counter(t[4].split(',')[0] for t in L).most_common(1)[0][0]
    fid=old[k]['id'] if k in old else nid; nid+= (k not in old)
    x0=L0+k[0]*dx; y0=B0+k[1]*dy; r6=lambda v:round(v,6)
    feats.append({'type':'Feature','id':fid,'geometry':{'type':'Polygon','coordinates':[[[r6(x0),r6(y0)],[r6(x0+dx),r6(y0)],[r6(x0+dx),r6(y0+dy)],[r6(x0),r6(y0+dy)],[r6(x0),r6(y0)]]]},'properties':{'tetelek':n,'profil':dict(prof.most_common()),'telepules':tel},'_k':k})
# övezettípus: a 100_racs.py típusközéppontjai (038-as 500 m-es cellák, Hellinger-tér)
O5=json.load(open(SRV+'cellatipusok_500m.json'))['features']
DIM=[a for a in BUD if a!='Besorolatlan']
SEC=sorted({s for f in O5 for s in f['properties']['profil']}|set(DIM))
def hell(c):
    v=np.array([c.get(s,0) for s in SEC],float); return np.sqrt(v/v.sum())
K=sorted({f['properties']['tipus'] for f in O5}); CEN=np.array([np.mean([hell(f['properties']['profil']) for f in O5 if f['properties']['tipus']==k],0) for k in K])
for f in feats: f['properties']['tipus']=int(K[int(np.argmin(((CEN-hell(f['properties']['profil']))**2).sum(1)))])
# Gi*: 8 szomszéd + maga, arány, feltételes permutáció 99 999, kétoldali, BH 5%; ff: p ≤ 0,001
AGN=json.load(open(SRV+'forro_pontok_200.json'))['agazatok']
rng=np.random.default_rng(1931); keys=[f['_k'] for f in feats]; kid={k:i for i,k in enumerate(keys)}; n=len(feats)
NB=[[kid[(k[0]+a,k[1]+b)] for a in (-1,0,1) for b in (-1,0,1) if (a or b) and (k[0]+a,k[1]+b) in kid] for k in keys]
NPERM=99999
def sample_noreplace(N,pool,m):
    idx=rng.integers(0,pool,(N,m))
    if m>1:
        while True:
            s=np.sort(idx,1); bad=(s[:,1:]==s[:,:-1]).any(1)
            if not bad.any(): break
            idx[bad]=rng.integers(0,pool,(bad.sum(),m))
    return idx
IDX={}
for i in range(n):
    m=len(NB[i]); IDX[i]=sample_noreplace(NPERM,n-1,m) if m else None
def bh(p,q=0.05):
    p=np.asarray(p); o=np.argsort(p); m=len(p); s=p[o]<=q*np.arange(1,m+1)/m; r=np.zeros(m,bool)
    if s.any(): r[o[:np.max(np.where(s)[0])+1]]=True
    return r
forro={}; ids=[f['id'] for f in feats]
for a,ag in enumerate(AGN):
    x=np.array([f['properties']['profil'].get(ag,0)/f['properties']['tetelek'] for f in feats])
    if x.sum()==0 or x.std()==0: forro[str(a)]={'f':[],'ff':[],'h':[]}; continue
    xb=x.mean(); S=x.std(); gi=np.zeros(n); p=np.ones(n)
    for i in range(n):
        J=NB[i]; m=len(J); W=m+1; obs=x[i]+x[J].sum()
        gi[i]=(obs-xb*W)/(S*np.sqrt((n*W-W*W)/(n-1)))
        if m==0: continue
        others=np.delete(x,i); sims=x[i]+others[IDX[i]].sum(1); mu=sims.mean()
        p[i]=(np.sum(np.abs(sims-mu)>=abs(obs-mu)-1e-12)+1)/(NPERM+1)
    sig=bh(p)
    forro[str(a)]={'f':[ids[i] for i in range(n) if sig[i] and gi[i]>0],'ff':[ids[i] for i in range(n) if sig[i] and gi[i]>0 and p[i]<=0.001],'h':[ids[i] for i in range(n) if sig[i] and gi[i]<0]}
for f in feats: f.pop('_k')
OUT=dict(P2); OUT['agazatok']=AGN; OUT['features']=feats; OUT['forro']=forro
OUT['tipus_modszer']='legközelebbi 1929-es típusközéppont (038-as 500 m-es cellák, Hellinger-tér), mint a budapesti rácsoknál'
json.dump(PC2,open(SRV+'peremvarosok_1931_cimtar.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(OUT,open(SRV+'peremvarosok_1931_200.json','w'),ensure_ascii=False,separators=(',',':'))
# összefoglaló
print('cellák',n,'(eddig',len(P2['features']),') szomszéd átlag %.2f'%np.mean([len(x) for x in NB]))
print('típus',sorted(collections.Counter(f['properties']['tipus'] for f in feats).items()))
for a,ag in enumerate(AGN):
    d=forro[str(a)]
    if d['f'] or d['h']:
        tl=collections.Counter(feats[ids.index(i)]['properties']['telepules'] for i in d['f'])
        print('forró',ag,len(d['f']),len(d['ff']),'hideg',len(d['h']),dict(tl))
c=collections.Counter(new); print('ágazatok',c.most_common())
tel=collections.defaultdict(collections.Counter)
for i,t in enumerate(PC['tetelek']): tel[t[4].split(',')[0]][new[i]]+=1
for tw,cc in tel.items():
    if sum(cc.values())>500:
        tot=sum(v for k,v in cc.items() if k!='Besorolatlan'); print(tw,tot,[(k,round(100*v/tot)) for k,v in cc.most_common(6) if k!='Besorolatlan'])
