# 244 – a végső adatkör egyező tételeinek teljes lapképes ellenőrzése: kivágatok és lapok (F01–F56), majd újraépítés és ábra
# A döntések: nyar/javitasok.json ('ellenorzes': 'lapkep' / 'csak_elso'); a cellák a megosztott kernelben futottak (E, Cj, page_img, LH, stat, zona3 stb.).

# --- kivágatok és lapok
print('E' in globals(), 'sheet3' in globals(), 'page_img' in globals(), 'Cj' in globals())
R5=E[(E.nyar_van)&(E.ell=='ket_olvasat_egyezik')].sort_values(['vol','id'])
print(len(R5), R5.vol.value_counts().to_dict())
import shutil, os
os.makedirs('nyar/crops5',exist_ok=True)
for r in R5.itertuples():
    rr=Cj.loc[r.id]; vol=rr.vol
    if vol in ('1906','1917'):
        shutil.copy(f'nyar/crops/{r.id}.png',f'nyar/crops5/{r.id}.png'); continue
    page=int(rr.page); col=int(rr.col); ncol=int(rr.ncol); y=float(rr.y); sc=int(rr.scale)
    im,hpt,ih=page_img(vol,page); W,H=im.size; yf=y/(sc*ih); lh=LH[vol]*H; cw=W/ncol
    im.crop((int(max(0,(col-1)*cw-0.1*cw)),int(max(0,yf*H-1.5*lh)),int(min(W,col*cw+0.1*cw)),int(min(H,yf*H+6.5*lh)))).save(f'nyar/crops5/{r.id}.png')
def block5(n,rid,label,W):
    im=Image.open(f'nyar/crops5/{rid}.png').convert('RGB')
    sc=W/im.width; im=im.resize((W,int(im.height*sc)),Image.LANCZOS)
    if im.height>420: im=im.crop((0,0,W,420))
    lines=[f'[{n}] {rid}']+label.split('\n'); th=22*len(lines)+6
    b=Image.new('RGB',(W,im.height+th),'white'); b.paste(im,(0,0)); d=ImageDraw.Draw(b)
    for j,l in enumerate(lines): d.text((5,im.height+3+22*j),l,fill=(190,0,0) if j else (0,0,160),font=FB if j==0 else FONT)
    d.line([(0,b.height-1),(W,b.height-1)],fill=(0,0,0),width=3); return b
def sheet5(rows,out,W=720,per_col=6):
    stacks=[]
    for ci in range(2):
        cr=rows[ci*per_col:(ci+1)*per_col]
        bl=[block5(ci*per_col+k+1,rid,lab,W) for k,(rid,lab) in enumerate(cr)]
        H=sum(b.height for b in bl) if bl else 1; S=Image.new('RGB',(W,H),'white'); yy=0
        for b in bl: S.paste(b,(0,yy)); yy+=b.height
        stacks.append(S)
    H=max(s.height for s in stacks); T=Image.new('RGB',(2*W+12,H),'white'); T.paste(stacks[0],(0,0)); T.paste(stacks[1],(W+12,0))
    ImageDraw.Draw(T).line([(W+6,0),(W+6,H)],fill=(0,0,0),width=4); T.save(out); return T.size
rows=[(r.id,f'{r.tipus2[:9]} | NY: {r.nyar} | TÉL: {r.tel}') for r in R5.itertuples()]
os.makedirs('nyar/lapok5',exist_ok=True); S5={}; sz=[]
for k in range(0,len(rows),12):
    nm=f'nyar/lapok5/F{k//12+1:02d}.png'; sz.append(sheet5(rows[k:k+12],nm)); S5[nm]=[x[0] for x in rows[k:k+12]]
json.dump(S5,open('nyar/lapok5/index.json','w'),indent=0)
print(len(S5), max(s[1] for s in sz))


# --- segédfüggvények a döntésekhez
J=json.load(open('nyar/javitasok.json',encoding='utf-8'))
LK='lapkep'
def ok(*ids):
    for i in ids:
        d=J.get(i,{}); d['ellenorzes']=LK; J[i]=d
def fx(i,**kw):
    d=J.get(i,{}); d.update(kw); d['ellenorzes']=LK; J[i]=d
S5=json.load(open('nyar/lapok5/index.json'))


# --- újraépítés és számok
exec(open('nyar_osszevet.py',encoding='utf-8').read())
F=E.copy(); F['ellenorzes']=[J.get(i,{}).get('ellenorzes','') for i in F.id]
F['ell']=[stat(r) for r in F.itertuples()]; F['nyar']=F.nyar.map(tisztit); F['tel']=F.tel.map(tisztit)
F.to_csv('nyar/ellenorzes_vegleges.csv',sep=';',index=False,encoding='utf-8')
exec(open('nyar_elemzes.py',encoding='utf-8').read())
E['nev']=[Cv2.loc[i,'nev2'] if i in Cv2.index else '' for i in E.id]
E['nyar']=E.nyar.map(fixlead); E['tel']=E.tel.map(fixlead); E['nyar_ker']=E.nyar.map(ker); E['tel_ker']=E.tel.map(ker)
E['nyar_van']=E.nyar.str.strip()!=''
E['zona']=[zona3(r) for r in E.itertuples()]
E['vresz']=[nearest_place(a,b) for a,b in zip(E.nyar_lat,E.nyar_lon)]
E['korszak']=E.vol.map(lambda v: '1947–1950' if v in ('1947','1948','1949','1950') else v)
E['kat']=np.where(E.tipus2.isin(['idenyuzem_nyari','idenyuzem_teli']),'idenyuzem','szemely')
E.to_csv('nyar/elemzes_alap.csv',sep=';',index=False,encoding='utf-8')
A=E[E.nyar_van]; Sz=A[A.kat=='szemely']
Z=pd.crosstab(Sz.korszak,Sz.zona).reindex(index=per,columns=zones).fillna(0).astype(int)
print(Z.to_string()); print((Z.div(Z.sum(axis=1),axis=0)*100).round(1).to_string())
print(pd.crosstab(A.korszak,A.kat,margins=True).to_string())
print(pd.crosstab(F.vol,F.ell,margins=True).loc['All'].to_dict(), pd.crosstab(F.vol,F.tipus2,margins=True).loc['All'].to_dict())
print(pd.crosstab(A.kat,A.ell).to_string())
P2=Sz[(Sz.tel.str.strip()!='')&(Sz.tel_ker!='')]
print(P2.groupby('korszak').size().to_dict(), (P2.groupby('korszak').tel_ker.apply(lambda s: round(100*s.isin(inner).mean(),1))).to_dict(), (P2.groupby('korszak').tel_ker.apply(lambda s: round(100*s.isin({'I','II','III','XI','XII'}).mean(),1))).to_dict())
d=P2.dropna(subset=['tav_km']); print(d.groupby('korszak').tav_km.median().round(1).to_dict())
B=E[(E.nyar_van)&(E.kat=='idenyuzem')]; print(B.zona.value_counts().to_dict(), B.groupby('korszak').size().to_dict())
V2=E[(E.vol.isin(['1929','1936']))&(E.kat=='szemely')&(E.nyar_szint=='hazszam')]; vv=V2[V2.v_tipus!='']
print(len(V2),len(vv),vv.v_tipus.value_counts().to_dict(),((vv.v_tipus=='mashol_bp')&(vv.v_tul_tel_m<=60)).sum())
print(A.nyar_szint.value_counts().to_dict())


# --- ábra és kimenetek
TT2=Sz[Sz.zona.str.startswith('Buda')].groupby(['vresz','korszak']).size().unstack(1).reindex(index=top8,columns=['1906','1917','1929','1936']).fillna(0).astype(int)
print(TT2.to_string())
apply_figure_style(sizes=(9,8,7))
fig,(a1,a2)=plt.subplots(1,2,figsize=(7.08,3.7),gridspec_kw=dict(width_ratios=[1.1,1]),layout='constrained')
left=np.zeros(len(per))
for z,l,c,h in zip(zones,zlab,COLS,hatch):
    v=Z[z].values; a1.barh(range(len(per)),v,left=left,color=c,edgecolor='white' if h=='' else '#555555',hatch=h,linewidth=0.6,label=l); left+=v
for i,t in enumerate(left): a1.text(t+6,i,f'{int(t)}',va='center',fontsize=7)
a1.set_yticks(range(len(per))); a1.set_yticklabels(per); a1.invert_yaxis()
a1.set_xlabel('Személyek nyári címmel'); a1.set_xlim(0,max(left)*1.13)
a1.set_title('Hol nyaraltak az előfizetők?',loc='left')
a1.legend(loc='upper left',bbox_to_anchor=(-0.02,-0.2),ncols=2,fontsize=7,frameon=False)
panel_letter(a1,'a')
for col,mk,c in [('1917','s','#a6a6a6'),('1929','o','#7fb3d5'),('1936','D','#2b6a8f')]:
    a2.scatter(TT2[col].values,y,marker=mk,s=22,color=c,label=col,zorder=3,edgecolor='#333333',linewidth=0.4)
a2.set_yticks(y); a2.set_yticklabels(top8); a2.invert_yaxis()
a2.set_xlabel('Személyek nyári címmel'); a2.grid(axis='x',color='#e5e5e5',lw=0.6); a2.set_axisbelow(True)
a2.set_title('Leggyakoribb budai városrészek',loc='left')
a2.legend(loc='upper left',bbox_to_anchor=(0.0,-0.2),ncols=3,fontsize=7,frameon=False); a2.margins(x=0.06)
panel_letter(a2,'b')
# Shows: Nyári címek: (a) vízszintes halmozott oszlop kötetenként, övezetek szerint; (b) pontdiagram városrészenként 1917, 1929, 1936. Buda aránya 1906–1936 között 90–93%, 1947–50-ben 61%; Svábhegy vezet.
# Changed: minden egyező olvasatú tétel lapképen ellenőrizve; újabb ismétlődések és nem nyári sorok törölve; n = 50, 169, 292, 382, 23.
# Methods:
# 1. A telefonkönyvek nyári/téli jelzésű tételei (1906–1950), két független olvasattal; minden tétel lapképen ellenőrizve és javítva (ahol a sor látszik), ismétlődések és nem nyári sorok törölve.
# 2. Csak a személyek/háztartások (szezonális üzemek nélkül), ellenőrzött nyári címmel.
# 3. Geokódolás: házszám → utca → városrész → település; övezet a kerületszám, ennek hiányában a hely (a Duna nyugati oldala = Buda) alapján.
# 4. (b) városrész: a legközelebbi OSM-városrészpont 1,5 km-en belül.
fig.savefig('nyar/abra/243_nyari_lakcimek.png',dpi=300)
check_figure(fig,'nyar/abra/243_nyari_lakcimek.png',final_width_in=7.2,min_pt=7)
plt.close(fig)
O_='C:/_GIS/_admin_HUN/_claude_tmp_nyar/'
shutil.copy('nyar/abra/243_nyari_lakcimek.png',O_+'243_nyari_lakcimek.png')
E[[c for c in ccols if c in E.columns]].to_csv(O_+'243_nyari_teli_cimek_tetelek.csv',sep=';',index=False,encoding='utf-8-sig')
Z.to_csv(O_+'243_szemelyek_ovezetek_kotetenkent.csv',sep=';',encoding='utf-8-sig'); TT2.to_csv(O_+'243_budai_varosreszek.csv',sep=';',encoding='utf-8-sig')
pd.crosstab(P2.korszak,P2.tel_ker).to_csv(O_+'243_teli_keruletek.csv',sep=';',encoding='utf-8-sig')
B[['vol','nev','nyar','tel','zona','megj']].to_csv(O_+'243_szezonalis_uzemek.csv',sep=';',index=False,encoding='utf-8-sig')
pd.crosstab(F.vol,F.ell,margins=True,margins_name='Összesen').to_csv(O_+'243_ellenorzes_kotetenkent.csv',sep=';',encoding='utf-8-sig')
pd.crosstab(F.vol,F.tipus2,margins=True,margins_name='Összesen').to_csv(O_+'243_tipusok_kotetenkent.csv',sep=';',encoding='utf-8-sig')
shutil.copy('nyar/javitasok.json',O_+'243_kezi_javitasok.json')
print(pd.crosstab(P2.korszak,P2.tel_ker).loc['1917'].to_dict())
