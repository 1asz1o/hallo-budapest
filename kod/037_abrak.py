import csv,collections,math,sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
OUT=sys.argv[1]
R=list(csv.DictReader(open(OUT+'/037_BPTEL_1929_szaknevsor_tetelek.csv',encoding='utf-8-sig'),delimiter=';'))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.edgecolor':'#bbbbbb','axes.labelcolor':'#333','xtick.color':'#555','ytick.color':'#333'})
INK='#222'
# 1 ágazatok
c=collections.Counter(r['agazat'] for r in R); it=sorted(c.items(),key=lambda x:x[1])
fig,ax=plt.subplots(figsize=(8,6.2))
ax.barh([k for k,_ in it],[v for _,v in it],color='#2a78d6',height=0.7)
for i,(k,v) in enumerate(it): ax.text(v+30,i,f'{v:,}'.replace(',',' '),va='center',fontsize=8,color='#444')
ax.set_title('A budapesti szaknévsor tételei ágazatok szerint, 1929',loc='left',color=INK,fontsize=11)
ax.set_xlabel('tételek száma'); ax.spines[['top','right']].set_visible(False); ax.grid(axis='x',color='#eee'); ax.set_axisbelow(True)
fig.text(0.01,0.01,'Forrás: Budapesti távbeszélő névsor 1929, szaknévsor (FSZEK/Hungaricana); saját feldolgozás. Egy cég több rovatban is szerepelhet.',fontsize=7,color='#666')
fig.tight_layout(rect=(0,0.03,1,1)); fig.savefig(OUT+'/abrak/037_abra1_agazatok.png',dpi=160); plt.close()
# 2 LQ hőtérkép
ROM=['I','II','III','IV','V','VI','VII','VIII','IX','X']
G=[r for r in R if (r['geo_kerulet'] or r['kerulet']) in ROM]
for r in G: r['k']=r['geo_kerulet'] or r['kerulet']
secs=[k for k,_ in sorted(collections.Counter(r['agazat'] for r in G).items(),key=lambda x:-x[1]) if k not in('Besorolatlan',)]
tot=len(G); kt=collections.Counter(r['k'] for r in G); st=collections.Counter(r['agazat'] for r in G); ks=collections.Counter((r['agazat'],r['k']) for r in G)
M=[[math.log2(((ks[(s,k)]+0.5)/kt[k])/(st[s]/tot)) for k in ROM] for s in secs]
cm=LinearSegmentedColormap.from_list('d',['#1c5cab','#86b6ef','#f0efec','#f2a27f','#c4471a'])
fig,ax=plt.subplots(figsize=(8.4,7))
im=ax.imshow(M,cmap=cm,vmin=-2,vmax=2,aspect='auto')
ax.set_xticks(range(len(ROM)),[k+'.' for k in ROM]); ax.set_yticks(range(len(secs)),secs)
for i,s in enumerate(secs):
    for j,k in enumerate(ROM):
        v=2**M[i][j]
        if v>=1.5 or v<=0.5: ax.text(j,i,f'{v:.1f}',ha='center',va='center',fontsize=7,color='white' if abs(M[i][j])>1.3 else INK)
ax.set_xlabel('kerület (1929)'); ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
cb=fig.colorbar(im,ax=ax,shrink=0.6,ticks=[-2,-1,0,1,2]); cb.ax.set_yticklabels(['¼×','½×','átlag','2×','4×']); cb.outline.set_visible(False)
ax.set_title('Telephelyi hányados: hol felülreprezentált egy ágazat?\nBudapest I–X. kerület, 1929',loc='left',color=INK,fontsize=10.5)
fig.text(0.01,0.01,'Hányados = ágazat aránya a kerületben / ágazat aránya a városban. A cellaszám csak ≥1,5 vagy ≤0,5 esetén látszik. n = %d földrajzilag azonosított tétel.'%tot,fontsize=7,color='#666')
fig.tight_layout(rect=(0,0.03,1,1)); fig.savefig(OUT+'/abrak/037_abra2_telephelyi_hanyados.png',dpi=160); plt.close()
# 3 kistérképek
P=[r for r in R if r['geo_lat']]
xs=[float(r['geo_lon']) for r in P]; ys=[float(r['geo_lat']) for r in P]
pick=[('Pénzügy, bank, biztosítás','#2a78d6'),('Gép-, vas- és fémipar','#eb6834'),('Textil, ruházat, divat','#1baf7a'),('Egészségügy','#e87ba4')]
fig,axs=plt.subplots(2,2,figsize=(9,9.4))
for ax,(s,col) in zip(axs.flat,pick):
    ax.scatter(xs,ys,s=0.6,color='#d6d5cf',linewidths=0)
    q=[r for r in P if r['agazat']==s]
    ax.scatter([float(r['geo_lon']) for r in q],[float(r['geo_lat']) for r in q],s=3,color=col,linewidths=0,alpha=0.8)
    ax.set_xlim(18.97,19.17); ax.set_ylim(47.44,47.56); ax.set_aspect(1/math.cos(math.radians(47.5)))
    ax.set_xticks([]); ax.set_yticks([]); [sp.set_visible(False) for sp in ax.spines.values()]
    ax.set_title(f'{s} (n = {len(q)})',fontsize=9.5,color=INK,loc='left')
fig.suptitle('Négy ágazat telephelyei Budapesten, 1929 (szürke: a szaknévsor összes földrajzilag azonosított tétele)',x=0.02,ha='left',fontsize=10.5,color=INK)
fig.text(0.02,0.01,'Helymeghatározás: a betűrendes tételek mai OSM-címpontjai (035) és a Budapest Időgép utcaszintű pontjai alapján. Kivágat: belső kerületek.',fontsize=7,color='#666')
fig.tight_layout(rect=(0,0.02,1,0.96)); fig.savefig(OUT+'/abrak/037_abra3_agazati_kisterkepek.png',dpi=160); plt.close()
# táblázat a jelentéshez
import json
json.dump({'agazat':c.most_common(),'lq':{s:{k:round(2**M[i][j],2) for j,k in enumerate(ROM)} for i,s in enumerate(secs)},'kt':kt,'n':tot},open('/tmp/o37/stat.json','w'),ensure_ascii=False)
