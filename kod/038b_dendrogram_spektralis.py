# 038b – a 038-as övezettípus-dendrogram újrarajzolása a spektrális, dendrogram-sorrendű színkulccsal (119/120); csak az 1. ábrát használjuk
import csv,collections,math,json,sys
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import linkage,dendrogram,fcluster
from scipy.spatial.distance import pdist
OUT=sys.argv[1]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.5,'axes.edgecolor':'#bbbbbb'})
INK='#222'; PAL=['#00c8e1','#466abf','#eb9247','#8e8300','#ab413e','#83ca71','#c4acdf','#e2c29f']
plt.rcParams['lines.linewidth']=1.7
ANAME=['Belső kereskedelmi–kisipari mag','Pénzügyi–irodai és budai lakóövezet','Közlekedési–faipari periféria','Építőanyag–vegyipari periféria','Jármű- és gépipari periféria','Fatelepek, építőanyag-ipar']
BNAME=['Belső kereskedelmi negyed','Szabadfoglalkozásúak','Tőzsde és gabona','Közlekedési tengelyek','Vegyes közép-gyűrű','Lakónegyedi szolg. I.','Kreatív–irodai','Lakónegyedi szolg. II.']
R=[r for r in csv.DictReader(open('/tmp/o37/037_BPTEL_1929_szaknevsor_tetelek.csv',encoding='utf-8-sig'),delimiter=';') if r['geo_lat']]
for r in R: r['x']=float(r['geo_lon']); r['y']=float(r['geo_lat'])
LAT0=47.5; KX=111320*math.cos(math.radians(LAT0)); KY=110540
def cell(r,m): return (int((r['x']-18.9)*KX//m), int((r['y']-47.35)*KY//m))
res={}
# ---------- A) rácscellák ágazati profil szerint (500 m) ----------
SEC=[s for s,_ in collections.Counter(r['agazat'] for r in R).most_common() if s!='Besorolatlan']
C=collections.defaultdict(collections.Counter)
for r in R:
    if r['agazat']!='Besorolatlan': C[cell(r,500)][r['agazat']]+=1
cells=[c for c,v in C.items() if sum(v.values())>=30]
X=np.array([[C[c][s] for s in SEC] for c in cells],float); X=np.sqrt(X/X.sum(1,keepdims=True))  # Hellinger
Z=linkage(X,'ward'); K=6; lab=fcluster(Z,K,'maxclust')
# klaszterek jellemzése: LQ
tot=np.array([sum(C[c][s] for c in cells) for s in SEC],float); tot/=tot.sum()
prof={}
for k in range(1,K+1):
    m=np.array([[C[c][s] for s in SEC] for c,l in zip(cells,lab) if l==k],float).sum(0); m/=m.sum()
    lq=m/tot; top=[SEC[i] for i in np.argsort(-lq)[:3]]
    prof[k]=dict(cellak=int((lab==k).sum()),tetelek=int(sum(sum(C[c].values()) for c,l in zip(cells,lab) if l==k)),jellemzo=[(SEC[i],round(float(lq[i]),2)) for i in np.argsort(-lq)[:4]])
# rendezzük a klasztereket tételszám szerint, rövid nevek
order=sorted(prof,key=lambda k:-prof[k]['tetelek']); ren={k:i for i,k in enumerate(order)}
lab2=np.array([ren[l] for l in lab])
res['racs']={'cellameret_m':500,'cellak':len(cells),'K':K,'klaszterek':[dict(id=ren[k]+1,**prof[k]) for k in order]}
fig,(a1,a2)=plt.subplots(1,2,figsize=(12,7.4),gridspec_kw={'width_ratios':[1,1.25]})
n=len(cells); memb={i:{int(lab2[i])} for i in range(n)}
for j,z in enumerate(Z): memb[n+j]=memb[int(z[0])]|memb[int(z[1])]
lcf=lambda i: PAL[next(iter(memb[i]))] if len(memb[i])==1 else '#999'
dA=dendrogram(Z,ax=a1,no_labels=True,link_color_func=lcf)
lv=[int(lab2[i]) for i in dA['leaves']]
st=0
for j in range(1,len(lv)+1):
    if j==len(lv) or lv[j]!=lv[st]:
        x0,x1=5+10*st,5+10*(j-1); t=lv[st]
        a1.plot([x0,x1],[-0.25,-0.25],color=PAL[t],lw=5,solid_capstyle='butt',clip_on=False)
        a1.text((x0+x1)/2,-0.4,__import__('textwrap').fill(f'{t+1}. '+ANAME[t],22) if x1-x0>=150 else f'{t+1}.',ha='center',va='top',fontsize=7.5,color=INK)
        st=j
a1.set_ylim(bottom=-0.05)
a1.set_title('A) 500 m-es cellák ágazati profiljának dendrogramja\n(Hellinger-távolság, Ward-módszer; vágás K = %d)'%K,loc='left',fontsize=9.5,color=INK)
a1.axhline(Z[-(K-1),2],color='#c4471a',lw=1,ls='--'); a1.set_yticks([]); [s.set_visible(False) for s in a1.spines.values()]
a2.scatter([r['x'] for r in R],[r['y'] for r in R],s=0.4,color='#e2e1db',linewidths=0)
for (cx,cy),l in zip(cells,lab2):
    x0=18.9+cx*500/KX; y0=47.35+cy*500/KY
    a2.add_patch(plt.Rectangle((x0,y0),500/KX,500/KY,color=PAL[l],alpha=0.85,lw=0.6,ec='white'))
a2.set_xlim(18.95,19.20); a2.set_ylim(47.43,47.58); a2.set_aspect(1/math.cos(math.radians(LAT0)))
a2.set_xticks([]); a2.set_yticks([]); [s.set_visible(False) for s in a2.spines.values()]
for k in order:
    i=ren[k]; j=', '.join(f'{s.split(",")[0]} {v:.1f}×' for s,v in prof[k]['jellemzo'][:2])
    a2.scatter([],[],marker='s',s=60,color=PAL[i],label=f'{i+1}. {ANAME[i]} ({prof[k]["cellak"]} cella): {j}')
a2.legend(loc='upper left',bbox_to_anchor=(0,-0.01),fontsize=7.5,frameon=False,ncol=1)
a2.set_title('Funkcionális övezettípusok (legalább 30 tétel/cella)',loc='left',fontsize=9.5,color=INK)
fig.text(0.01,0.005,'Forrás: 1929-es szaknévsor (037), saját számítás. A típusok jellemzése: az ágazat aránya a típusban / aránya az összes cellában.',fontsize=7,color='#666')
fig.tight_layout(rect=(0,0.03,1,1)); fig.subplots_adjust(bottom=0.2); fig.savefig(OUT+'/abrak/038_abra1_cellak_dendrogram_terkep.png',dpi=160); plt.close()
# ---------- B) rovatok térbeli együttállás szerint (1 km-es cellák) ----------
F=[r for r in R if not r['rovat_ellenorizendo']]
import re
cnt=collections.Counter(r['fo_rovat'] for r in F)
rov=[k for k,v in cnt.items() if v>=60 and len(k)>=4 and not re.search(r'[A-ZÁÉ]{2,}\s|LL|-$|^És ',k)]
cc=collections.Counter(cell(r,1000) for r in F); cl=sorted(c for c,v in cc.items() if v>=20); ix={c:i for i,c in enumerate(cl)}
M=np.zeros((len(rov),len(cl))); ri={k:i for i,k in enumerate(rov)}
for r in F:
    c=cell(r,1000)
    if r['fo_rovat'] in ri and c in ix: M[ri[r['fo_rovat']],ix[c]]+=1
tot=np.array([cc[c] for c in cl],float)
P=(M+0.5)/(M.sum(1,keepdims=True)+0.5*len(cl)); Q=tot/tot.sum()
L=np.log(P/Q)   # cellánkénti telephelyi hányados logaritmusa
Lz=(L-L.mean(1,keepdims=True))/L.std(1,keepdims=True); Z2=linkage(Lz,'ward'); KR=8
g=fcluster(Z2,KR,'maxclust'); thr=Z2[-(KR-1),2]
def med_d(ks):
    d=[math.hypot((r['x']-19.0548)*KX,(r['y']-47.4977)*KY)/1000 for r in F if r['fo_rovat'] in ks]
    return float(np.median(d))
gm={l:med_d({k for k,x in zip(rov,g) if x==l}) for l in set(g)}
gord={l:i for i,l in enumerate(sorted(gm,key=gm.get))}
n2=len(rov); mb={i:{gord[int(g[i])]} for i in range(n2)}
for j,z in enumerate(Z2): mb[n2+j]=mb[int(z[0])]|mb[int(z[1])]
lc2=lambda i: PAL[next(iter(mb[i]))] if len(mb[i])==1 else '#9a9a9a'
fig,ax=plt.subplots(figsize=(15,8.2))
dB=dendrogram(Z2,ax=ax,labels=[f'{(k if len(k)<=34 else k[:32]+"…")} ({cnt[k]})' for k in rov],orientation='top',link_color_func=lc2,leaf_font_size=7.2,leaf_rotation=90)
ax.axhline(thr,color='#c4471a',lw=1,ls='--')
lv=[gord[int(g[i])] for i in dB['leaves']]; st=0
for j in range(1,len(lv)+1):
    if j==len(lv) or lv[j]!=lv[st]:
        x0,x1=5+10*st,5+10*(j-1); t=lv[st]
        ax.annotate('',xy=(x0-3,0),xytext=(x1+3,0),xycoords=('data','axes fraction'))
        ax.plot([x0-3,x1+3],[-0.56,-0.56],transform=ax.get_xaxis_transform(),color=PAL[t],lw=6,solid_capstyle='butt',clip_on=False)
        ax.text((x0+x1)/2,-0.59,BNAME[t].replace(' ','\n',1) if x1-x0<80 else BNAME[t],transform=ax.get_xaxis_transform(),ha='center',va='top',fontsize=7.5,color=INK)
        st=j
ax.set_title('B) Rovatok térbeli együttállása, 1929 (1 km-es cellánkénti telephelyi hányados, soronként standardizálva, Ward-módszer; vágás %d csoportra)'%KR,loc='left',fontsize=10,color=INK)
ax.set_ylabel('Ward-távolság'); [s_.set_visible(False) for s_ in (ax.spines['top'],ax.spines['right'])]
fig.text(0.01,0.01,'≥60 tételes, nem ellenőrizendő rovatok; zárójelben a tételszám. A 34 karakternél hosszabb rovatnevek rövidítve. A csoportnevek a 038-as jelentés táblázata szerint.',fontsize=7,color='#666')
fig.subplots_adjust(left=0.05,right=0.99,top=0.93,bottom=0.40); fig.savefig(OUT+'/abrak/038_abra2_rovatok_dendrogram.png',dpi=160); plt.close()
grp=collections.defaultdict(list)
for k,l in zip(rov,g): grp[int(l)].append(k)
# csoportok súlypontja és központtól mért medián távolsága (Deák tér)
res['rovatok']={'n_rovat':len(rov),'K':KR,'csoportok':sorted([dict(rovatok=v,median_tav_km=round(med_d(set(v)),2),tetel=sum(cnt[x] for x in v)) for v in grp.values()],key=lambda x:x['median_tav_km'])}
# ---------- C) kerületek dendrogramja ----------
ROM=['I','II','III','IV','V','VI','VII','VIII','IX','X']
KC=collections.defaultdict(collections.Counter)
for r in R:
    k=r['geo_kerulet'] or r['kerulet']
    if k in ROM and r['agazat']!='Besorolatlan': KC[k][r['agazat']]+=1
X3=np.array([[KC[k][s] for s in SEC] for k in ROM],float); X3=np.sqrt(X3/X3.sum(1,keepdims=True))
Z3=linkage(X3,'ward')
fig,ax=plt.subplots(figsize=(6.5,3.8))
dendrogram(Z3,ax=ax,labels=[k+'.' for k in ROM],color_threshold=0,above_threshold_color='#8fbcef')
ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]
ax.set_title('C) Kerületek ágazati profiljának dendrogramja, 1929\n(Hellinger-távolság, Ward-módszer)',loc='left',fontsize=9.5,color=INK)
fig.tight_layout(); fig.savefig(OUT+'/abrak/038_abra3_keruletek_dendrogram.png',dpi=160); plt.close()
res['keruletek_osszevonasi_sorrend']=[[ROM[int(a)] if a<10 else f'#{int(a)}' for a in z[:2]]+[round(float(z[2]),3)] for z in Z3]
# cella-tábla QGIS-hez
with open(OUT+'/038_BPTEL_1929_cellatipusok_500m.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,delimiter=';'); w.writerow(['cella_x','cella_y','lon_min','lat_min','lon_max','lat_max','tipus','tetelek']+SEC)
    for (cx,cy),l in zip(cells,lab2):
        x0=18.9+cx*500/KX; y0=47.35+cy*500/KY
        w.writerow([cx,cy,round(x0,6),round(y0,6),round(x0+500/KX,6),round(y0+500/KY,6),l+1,sum(C[(cx,cy)].values())]+[C[(cx,cy)][s] for s in SEC])
json.dump(res,open(OUT+'/038_stat.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False)[:5000])
