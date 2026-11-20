import pickle,csv,math,collections
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.colors import LightSource,LinearSegmentedColormap
from scipy.ndimage import gaussian_filter
d=pickle.load(open('alap.pkl','rb')); KX,KY=d['KX'],d['KY']
P=lambda lon,lat:((lon-19.05)*KX,(lat-47.5)*KY)
OUT='/tmp/o38/abrak/'
C=list(csv.DictReader(open('/tmp/o38/038_BPTEL_1929_cellatipusok_500m.csv',encoding='utf-8-sig'),delimiter=';'))
S=[r for r in csv.DictReader(open('/tmp/o37/037_BPTEL_1929_szaknevsor_tetelek.csv',encoding='utf-8-sig'),delimiter=';') if r['geo_lat']]
SX=np.array([P(float(r['geo_lon']),float(r['geo_lat'])) for r in S])
ANAME=['Belső kereskedelmi–kisipari mag','Pénzügyi–irodai, budai lakóövezet','Közlekedési–faipari periféria','Építőanyag–vegyipari periféria','Jármű- és gépipari periféria','Fatelepek, építőanyag-ipar']
XL,YL=(-6500,9500),(-6500,7500)
def polys(ax,g,**k):
    for p in getattr(g,'geoms',[g]):
        if p.is_empty: continue
        x,y=p.exterior.xy; ax.fill(x,y,**k)
def holes(ax,g,col):
    for p in getattr(g,'geoms',[g]):
        for i in p.interiors: x,y=i.xy; ax.fill(x,y,color=col,zorder=3)
def lines(ax,g,**k):
    for l in getattr(g,'geoms',[g]): x,y=l.xy; ax.plot(x,y,**k)
from shapely.ops import unary_union as _uu
_mask=_uu([d['duna'].buffer(90),d['hull'].boundary.buffer(200)])
_bl=_uu([g.boundary for g in d['ker'].values()]).difference(_mask)
def borders(ax,**k):
    for l in getattr(_bl,'geoms',[_bl]):
        if l.length>150: x,y=l.xy; ax.plot(x,y,**k)
def klabels(ax,**k):
    for kk,g in d['ker'].items():
        c=g.representative_point() if kk!='I' else max(getattr(g,'geoms',[g]),key=lambda p:p.area).representative_point()
        if XL[0]<c.x<XL[1] and YL[0]<c.y<YL[1]: ax.text(c.x,c.y,kk+'.',ha='center',va='center',**k)
def cellrects(ax,pal,**k):
    for r in C:
        x0,y0=P(float(r['lon_min']),float(r['lat_min'])); x1,y1=P(float(r['lon_max']),float(r['lat_max']))
        ax.add_patch(plt.Rectangle((x0,y0),x1-x0,y1-y0,facecolor=pal[int(r['tipus'])-1],**k))
def frame(ax):
    ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect(1); ax.set_xticks([]); ax.set_yticks([])
def legend(ax,pal,fc,tc,loc='lower right',font=None):
    for i,n in enumerate(ANAME): ax.scatter([],[],marker='s',s=70,color=pal[i],label=f'{i+1}. {n}')
    L=ax.legend(loc=loc,fontsize=7.5,frameon=True,facecolor=fc,edgecolor='none',labelcolor=tc,prop=font)
    return L
def scalebar(ax,col,y=-6000,x=6500,font=None):
    ax.plot([x,x+2000],[y,y],color=col,lw=2.5,solid_capstyle='butt'); ax.text(x+1000,y+180,'2 km',ha='center',color=col,fontsize=7.5,fontfamily=font)
ROADW={'trunk':1.6,'primary':1.1,'secondary':0.6}
# ---------- 1. Világos pasztell, enyhe dombornyomás ----------
pal1=['#a9c9f0','#f6b9a1','#a3dcc4','#f5d898','#f1bfd4','#b9dfae']
fig,ax=plt.subplots(figsize=(9,8.4)); fig.patch.set_facecolor('#f6f3ec'); ax.set_facecolor('#f6f3ec')
polys(ax,d['hull'],color='#efeae0',zorder=0)
polys(ax,d['duna'],color='#cfe2ec',zorder=2,path_effects=[pe.withStroke(linewidth=2.2,foreground='#9fc3d6')]); holes(ax,d['duna'],'#efeae0')
for k,w in ROADW.items(): lines(ax,d['roads'][k],color='white',lw=w+1.0,zorder=4,path_effects=[pe.withStroke(linewidth=w+2.2,foreground='#d9d3c7')])
cellrects(ax,pal1,edgecolor='white',lw=0.9,alpha=0.92,zorder=5,path_effects=[pe.withSimplePatchShadow(offset=(1.6,-1.6),shadow_rgbFace='#8a8273',alpha=0.35)])
borders(ax,color='#8b7f6e',lw=0.9,ls=(0,(4,2)),zorder=6)
klabels(ax,fontsize=10,color='#6b6155',fontweight='bold',zorder=7,path_effects=[pe.withStroke(linewidth=3,foreground='#f6f3ec')])
frame(ax); [s.set_visible(False) for s in ax.spines.values()]
legend(ax,pal1,'#f6f3ec','#4a4339'); scalebar(ax,'#6b6155',x=-6000)
ax.set_title('1. „Világos pasztell” – enyhe árnyékolás, puha alaptérkép',loc='left',fontsize=11,color='#3d362e')
fig.text(0.02,0.015,'Duna, főutak: OSM (mai állapot) · kerülethatárok: 1929, becslés a geokódolt címekből · övezettípusok: 038',fontsize=7,color='#7d7468')
fig.tight_layout(); fig.savefig(OUT+'038_stilus1_pasztell.png',dpi=170,facecolor=fig.get_facecolor()); plt.close()
# ---------- 2. Régi térkép (szépia, vízvonalak, keret) ----------
pal2=['#c9b48a','#b98e6e','#8fa58b','#d6bf7a','#b7898f','#9aa36f']
SER='DejaVu Serif'
fig,ax=plt.subplots(figsize=(9,8.4)); BG='#eee2c6'; fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
rng=np.random.default_rng(1); ax.imshow(rng.normal(0,1,(300,300)),extent=(*XL,*YL),cmap=LinearSegmentedColormap.from_list('p',['#e6d7b5','#f2e7cd']),alpha=0.55,zorder=0,interpolation='bicubic')
dz=d['duna']
for i,b in enumerate([0,-25,-55,-90,-130]):
    g=dz.buffer(b)
    if g.is_empty: continue
    for p in getattr(g,'geoms',[g]): x,y=p.exterior.xy; ax.plot(x,y,color='#6d8a96',lw=0.9 if i==0 else 0.45,alpha=1 if i==0 else 0.8-0.12*i,zorder=3)
polys(ax,dz,color='#cfd9cf',zorder=2)
for k,w in ROADW.items(): lines(ax,d['roads'][k],color='#8c6f4f',lw=w*0.75,zorder=4,alpha=0.8)
cellrects(ax,pal2,edgecolor='#5b4630',lw=0.5,alpha=0.75,zorder=5,hatch='////')
borders(ax,color='#7a2e1f',lw=1.1,ls=(0,(6,2,1,2)),zorder=6)
klabels(ax,fontsize=12,color='#7a2e1f',fontfamily=SER,fontstyle='italic',zorder=7,path_effects=[pe.withStroke(linewidth=3,foreground=BG)])
frame(ax)
for s in ax.spines.values(): s.set_color('#3b2d1e'); s.set_linewidth(2.2)
ax.plot([XL[0]+150,XL[1]-150,XL[1]-150,XL[0]+150,XL[0]+150],[YL[0]+150,YL[0]+150,YL[1]-150,YL[1]-150,YL[0]+150],color='#3b2d1e',lw=0.6)
import matplotlib.font_manager as fm
legend(ax,pal2,'#f1e7cf','#3b2d1e',font=fm.FontProperties(family=SER,size=7.5)); scalebar(ax,'#3b2d1e',x=-6000,font=SER)
ax.text(XL[0]+600,YL[1]-700,'BUDAPEST\nszékesfőváros iparai és szolgáltatásai\n1929',fontfamily=SER,fontsize=13,color='#3b2d1e',va='top',linespacing=1.3)
ax.text(8800,6400,'É\n↑',fontfamily=SER,fontsize=12,ha='center',color='#3b2d1e')
fig.text(0.02,0.015,'2. „Régi térkép” – szépia papír, vízvonalak, kettős keret, talpas betű',fontsize=8,color='#3b2d1e',fontfamily=SER)
fig.tight_layout(); fig.savefig(OUT+'038_stilus2_regi_terkep.png',dpi=170,facecolor=fig.get_facecolor()); plt.close()
# ---------- 3. Éjszakai „fényvárosi” ----------
fig,ax=plt.subplots(figsize=(9,8.4)); BG='#0f1a2e'; fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
polys(ax,d['duna'],color='#173253',zorder=2,path_effects=[pe.withStroke(linewidth=2,foreground='#24507e')]); holes(ax,d['duna'],BG)
for k,w in ROADW.items(): lines(ax,d['roads'][k],color='#2c4466',lw=w*0.8,zorder=3)
borders(ax,color='#5b6f8f',lw=0.7,ls=(0,(3,3)),zorder=4)
GL={'Pénzügy, bank, biztosítás':'#ffd27a','Gép-, vas- és fémipar':'#ff8f6b','Textil, ruházat, divat':'#7ee0c3','Egészségügy':'#f5a3d0'}
for s,col in GL.items():
    q=np.array([SX[i] for i,r in enumerate(S) if r['agazat']==s])
    for sz,al in [(30,0.03),(10,0.08),(1.6,0.9)]: ax.scatter(q[:,0],q[:,1],s=sz,color=col,alpha=al,linewidths=0,zorder=5)
    ax.scatter([],[],s=30,color=col,label=f'{s} ({len(q)})')
klabels(ax,fontsize=10,color='#8ea4c8',zorder=7)
frame(ax); [s.set_visible(False) for s in ax.spines.values()]
L=ax.legend(loc='lower right',fontsize=8,frameon=False,labelcolor='#d8e2f2'); scalebar(ax,'#8ea4c8',x=-6000)
ax.set_title('3. „Éjszakai fényváros” – izzó pontok sötét alapon (négy ágazat tételei)',loc='left',fontsize=11,color='#e6edf7')
fig.tight_layout(); fig.savefig(OUT+'038_stilus3_ejszakai.png',dpi=170,facecolor=fig.get_facecolor()); plt.close()
# ---------- 4. „Telefondomborzat” – sűrűség mint dombormű ----------
res=40; nx=int((XL[1]-XL[0])/res); ny=int((YL[1]-YL[0])/res)
H,_,_=np.histogram2d(SX[:,1],SX[:,0],bins=[ny,nx],range=[YL,XL]); Hs=gaussian_filter(H,4)
Zs=np.sqrt(np.clip(Hs-0.004,0,None))
ls=LightSource(azdeg=315,altdeg=40)
cm=LinearSegmentedColormap.from_list('t',['#f4f1ea','#e9dcc3','#d9b48f','#c27d5c','#8c4a3c'])
rgb=ls.shade(Zs,cmap=cm,vert_exag=900,blend_mode='soft',vmin=0,vmax=Zs.max()*0.8)
fig,ax=plt.subplots(figsize=(9,8.4)); fig.patch.set_facecolor('#f4f1ea')
ax.imshow(rgb,extent=(*XL,*YL),origin='lower',zorder=1)
polys(ax,d['duna'],color='#b9d3e0',zorder=2,alpha=0.95,path_effects=[pe.withStroke(linewidth=1.5,foreground='#7fa8bd')]);
for k,w in ROADW.items(): lines(ax,d['roads'][k],color='white',lw=w*0.7,alpha=0.7,zorder=3)
borders(ax,color='#4d3b30',lw=0.8,ls=(0,(4,2)),zorder=4)
klabels(ax,fontsize=10,color='#3b2d24',fontweight='bold',zorder=7,path_effects=[pe.withStroke(linewidth=3,foreground='#f4f1ea')])
frame(ax); [s.set_visible(False) for s in ax.spines.values()]; scalebar(ax,'#3b2d24',x=-6000)
ax.set_title('4. „Telefondomborzat” – a szaknévsori tételek sűrűsége dombormű-árnyékolással',loc='left',fontsize=11,color='#3b2d24')
fig.text(0.02,0.015,'Magasság ≈ √(tételsűrűség), 40 m-es rács, Gauss-simítás (σ = 160 m), megvilágítás ÉNy-ról',fontsize=7,color='#6b5a4e')
fig.tight_layout(); fig.savefig(OUT+'038_stilus4_domborzat.png',dpi=170,facecolor=fig.get_facecolor()); plt.close()
print('ok')
