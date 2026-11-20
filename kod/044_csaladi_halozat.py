import csv,re,collections,json,math,unicodedata
A=list(csv.DictReader(open('/mnt/user-data/outputs/AI_BP_TELEFON/07_szaknevsor/037_BPTEL_1929-05_tetelek_v27_agazattal.csv',encoding='utf-8-sig'),delimiter=';'))
A=[a for a in A if a['nev'] and a['csoport_tipus'].find('ismetles')<0 or (a['nev'] and a['kanonikus_id']==a['id'])]
def fold(s): return unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode()
STOP=set(fold(w) for w in 'Magyar Első Budapesti Budapest Általános Pesti Hungária Unio Országos Fővárosi Székesfővárosi Királyi Kir M. Nemzeti Központi Kereskedelmi Ipari Egyesült Új Ujpesti Újpesti Dr Özv Ifj Id Nagy Kis Szent Szt Hazai Angol Amerikai Osztrák Német Francia Olasz Svéd Belvárosi Lipótvárosi Gyár Gyárak Rt R.-T. Részvénytársaság Társaság Cég Iroda Vállalat Kereskedés Áruház Bank Takarékpénztár Intézet Egyesület Szövetkezet Hangya Fonciere Phönix Gizella Ganz'.split())
OWN=re.compile(r'gyáros|gyára? tul|tulajd|tul\b|tul\.|nagykeresk|bankár|cégtul|társtul|igazgató|r\.-t\. ig|cégvezet|beltag|vezérigazg|elnök',re.I)
PERS=re.compile(r"^([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüűA-Z\-']{2,})\s+([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]{2,})")
FIRMSUR=[re.compile(p) for p in [r"([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű\-]{2,})(?:\s+[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű\.]{1,})*\s+és\s+(?:Társa|Társai|Fia|Fiai|Fivére|Neje|Veje|Testvér)",
  r"([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű\-]{2,})\s+(?:Testvérek|testvérek|fivérek)", r"([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű\-]{2,})-féle",
  r"tul(?:ajdonos)?\.?,?:?\s+([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű\-]{2,})\s+[A-ZÁÉÍÓÖŐÚÜŰ]", r"^([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű\-]{2,})\s+[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű\.]+\s+(?:és|r\.-t|rt|cég|gyár)" ]]
def person(a):
    m=PERS.match(a['nev'].strip())
    if not m: return None
    s,g=m.group(1),m.group(2)
    if fold(s) in STOP: return None
    return (fold(s),fold(g))
rows=[]
for a in A:
    geo=bool(a['geo_lat']); sec=a['szak_fo_agazat']
    biz=bool(sec) and sec not in ('Magánszemélyek és egyéb','Besorolatlan')
    p=person(a) if a['elofizeto_tipus']!='szervezet' else None
    fam=set()
    txt=a['nev']+' | '+a['jelleg']
    for rx in FIRMSUR:
        for m in rx.finditer(txt):
            if fold(m.group(1)) not in STOP: fam.add(fold(m.group(1)))
    if biz and p: fam.add(p[0])
    rows.append(dict(id=a['id'],nev=a['nev'],jelleg=a['jelleg'],ker=a['kerulet'],lat=float(a['geo_lat']) if geo else None,lon=float(a['geo_lon']) if geo else None,
        sec=sec if biz else '',person=p,fam=sorted(fam),lakas=a['lakas']=='1',own=bool(OWN.search(a['jelleg'])),dr=a['dr']=='1',no=a['no']=='1',szervezet=a['elofizeto_tipus']=='szervezet'))
# vezetéknév-gyakoriság a magánszemélyek között
sur=collections.Counter(r['person'][0] for r in rows if r['person'])
json.dump({'rows':rows,'sur':sur},open('/home/claude/work/net/rows.json','w'),ensure_ascii=False)
B=[r for r in rows if r['sec']]
print('osszes',len(rows),'uzleti',len(B),'csaladnevvel',sum(1 for r in B if r['fam']),'lakas',sum(r['lakas'] for r in rows),'tulaj-jelleg',sum(r['own'] for r in rows))
# lakás–üzlet párok azonos teljes névvel
byp=collections.defaultdict(list)
for r in rows:
    if r['person']: byp[r['person']].append(r)
pairs=[(b,h) for k,v in byp.items() for b in v if b['sec'] for h in v if h['lakas'] and h is not b]
print('azonos nev uzlet+lakas par',len(pairs),'szemely',len({b['person'] for b,_ in pairs}))
print(sur.most_common(15))
import json,collections,math,random
import numpy as np
D=json.load(open('/home/claude/work/net/rows.json')); rows=D['rows']; sur=collections.Counter(D['sur'])
KX=111320*math.cos(math.radians(47.5)); KY=110540
xy=lambda r:((r['lon']-19.05)*KX,(r['lat']-47.5)*KY)
B=[r for r in rows if r['sec'] and r['lat']]
# magánlakás-jellegű tételek: kifejezett lakás, vagy szaknévsoron kívüli személy
H=[r for r in rows if r['lat'] and r['person'] and not r['szervezet'] and (r['lakas'] or not r['sec'])]
print('uzleti pont',len(B),'lakas-jellegu',len(H))
MAXF=6   # ritka családnevek: legfeljebb 6 személyes tétel a teljes névsorban
fam_sec=collections.defaultdict(collections.Counter); fam_biz=collections.defaultdict(list)
for b in B:
    for f in b['fam']:
        if 1<=sur.get(f,0)<=MAXF or (sur.get(f,0)==0):
            fam_sec[f][b['sec']]+=1; fam_biz[f].append(b)
# ágazatot "kézben tartó" család: ugyanabban az ágazatban legalább 2 üzleti tétel
hold={f:[s for s,n in c.items() if n>=2] for f,c in fam_sec.items()}
hold={f:v for f,v in hold.items() if v}
print('csaladok uzleti tetellel',len(fam_sec),'agazatot tarto (>=2 tetel)',len(hold))
fam_home=collections.defaultdict(list)
for h in H:
    f=h['person'][0]
    if f in hold:
        # kizárjuk, ha a lakás címe azonos egy családi üzlettel (az üzlet maga)
        if any(abs(h['lat']-b['lat'])<1e-4 and abs(h['lon']-b['lon'])<1e-4 for b in fam_biz[f]): continue
        fam_home[f].append(h)
print('csaladi lakasok',sum(len(v) for v in fam_home.values()),'csalad lakassal',len(fam_home))
json.dump({'hold':hold,'fam_home':{f:[h['id'] for h in v] for f,v in fam_home.items()},'fam_biz':{f:[b['id'] for b in fam_biz[f]] for f in hold}},open('/home/claude/work/net/halozat.json','w'),ensure_ascii=False)
# ágazatonként: családi lakások kerületi megoszlása a bázishoz (összes lakás-jellegű) képest
ROM=['I','II','III','IV','V','VI','VII','VIII','IX','X']
base=collections.Counter(h['ker'] for h in H if h['ker'] in ROM); bt=sum(base.values())
secs=collections.Counter(s for f,v in hold.items() if f in fam_home for s in v)
res={}
rng=np.random.default_rng(42)
Hk=np.array([h['ker'] for h in H]); HXY=np.array([xy(h) for h in H])
for s,nf in secs.most_common():
    homes=[h for f,v in hold.items() if s in v for h in fam_home.get(f,[])]
    if len(homes)<25: continue
    c=collections.Counter(h['ker'] for h in homes if h['ker'] in ROM); n=sum(c.values())
    lq={k:round((c[k]/n)/(base[k]/bt),2) for k in ROM if base[k]}
    # összenyomottság: átlagos távolság a lakások súlypontjától vs véletlen minta
    P=np.array([xy(h) for h in homes]); obs=np.mean(np.hypot(*(P-P.mean(0)).T))
    sims=[]
    for _ in range(999):
        Q=HXY[rng.choice(len(H),len(homes),replace=False)]; sims.append(np.mean(np.hypot(*(Q-Q.mean(0)).T)))
    p=(1+sum(x<=obs for x in sims))/1000
    # távolság a saját ágazat üzleteitől
    S=np.array([xy(b) for b in B if b['sec']==s]); 
    dmin=lambda X: np.median(np.min(np.hypot(X[:,None,0]-S[None,:,0],X[:,None,1]-S[None,:,1]),axis=1))
    dobs=dmin(P); dsim=np.median([dmin(HXY[rng.choice(len(H),len(homes),replace=False)]) for _ in range(199)])
    top=sorted(lq.items(),key=lambda x:-x[1])[:3]
    res[s]=dict(csaladok=nf,lakasok=len(homes),lq_top=top,szoras_m=round(float(obs)),szoras_veletlen_m=round(float(np.median(sims))),p_osszenyomott=round(p,3),
                tav_agazati_uzlettol_m=round(float(dobs)),tav_veletlen_m=round(float(dsim)))
    print(s,res[s])
json.dump(res,open('/home/claude/work/net/agazati_lakas_stat.json','w'),ensure_ascii=False,indent=1)
# baseline overall
print('bazis kerulet', {k:round(base[k]/bt,3) for k in ROM})
import json,collections,math,sys
import numpy as np
sys.path.insert(0,'/home/claude/work/sz'); from sector import sector
D=json.load(open('/home/claude/work/net/rows.json')); rows=D['rows']; sur=collections.Counter(D['sur'])
KX=111320*math.cos(math.radians(47.5)); KY=110540
xy=lambda r:((r['lon']-19.05)*KX,(r['lat']-47.5)*KY)
ROM=['I','II','III','IV','V','VI','VII','VIII','IX','X']
H=[r for r in rows if r['lat'] and r['person'] and not r['szervezet'] and (r['lakas'] or not r['sec'])]
O=[r for r in H if r['own']]
for r in O: r['osec']=sector(r['jelleg'])
print('tulajdonosi/vezetoi szemely lakas-jellegu cimmel',len(O),collections.Counter(r['osec'] for r in O).most_common(12))
base=collections.Counter(h['ker'] for h in H if h['ker'] in ROM); bt=sum(base.values())
rng=np.random.default_rng(7)
Hk=np.array([h['ker'] for h in H])
def lqtest(group):
    k=np.array([g['ker'] for g in group]); n=len(group); out={}
    sims={K:[] for K in ROM}
    for _ in range(999):
        s=Hk[rng.choice(len(H),n,replace=False)]
        for K in ROM: sims[K].append((s==K).mean())
    for K in ROM:
        obs=(k==K).mean(); exp=base[K]/bt
        p_hi=(1+sum(x>=obs for x in sims[K]))/1000; p_lo=(1+sum(x<=obs for x in sims[K]))/1000
        out[K]=dict(arany=round(float(obs),3),lq=round(float(obs/exp),2) if exp else None,p_felul=round(p_hi,3),p_alul=round(p_lo,3))
    return out
res={'osszes_tulajdonos_vezeto':dict(n=len(O),keruletek=lqtest(O))}
for s,n in collections.Counter(r['osec'] for r in O).most_common():
    if n<40 or s in('Besorolatlan',): continue
    g=[r for r in O if r['osec']==s]; res[s]=dict(n=n,keruletek=lqtest(g))
for s,v in res.items():
    sig=[(K,d['lq'],d['p_felul']) for K,d in v['keruletek'].items() if d['p_felul']<=0.01]
    sigl=[(K,d['lq'],d['p_alul']) for K,d in v['keruletek'].items() if d['p_alul']<=0.01]
    print(s,v['n'],'FELUL:',sig,'ALUL:',sigl)
json.dump(res,open('/home/claude/work/net/tulajdonos_lakas_stat.json','w'),ensure_ascii=False,indent=1)
# családi hálózat: ritka nevű családok több ágazatban
B=[r for r in rows if r['sec']]
fs=collections.defaultdict(set); fn=collections.Counter()
for b in B:
    for f in b['fam']:
        if 1<=sur.get(f,0)<=6 or sur.get(f,0)==0: fs[f].add(b['sec']); fn[f]+=1
multi={f:s for f,s in fs.items() if len(s)>=2}
E=collections.Counter()
for f,s in multi.items():
    s=sorted(s)
    for i in range(len(s)):
        for j in range(i+1,len(s)): E[(s[i],s[j])]+=1
print('tobbagazatu csaladok',len(multi),'elek',len(E)); print(E.most_common(12))
json.dump({'csaladok':{f:sorted(s) for f,s in multi.items()},'elek':[[a,b,w] for (a,b),w in E.items()],'tetelszam':fn},open('/home/claude/work/net/agazati_halo.json','w'),ensure_ascii=False)
import json,collections,math,random
import numpy as np
D=json.load(open('/home/claude/work/net/rows.json')); rows=D['rows']; sur=collections.Counter(D['sur'])
KX=111320*math.cos(math.radians(47.5)); KY=110540
B=[r for r in rows if r['sec']]
# család–ágazat incidencia (ritka nevek)
inc=collections.defaultdict(set)
for b in B:
    for f in b['fam']:
        if 1<=sur.get(f,0)<=6 or sur.get(f,0)==0: inc[f].add(b['sec'])
fams=[f for f,s in inc.items()]
pairs=[(f,s) for f in fams for s in inc[f]]
def cooc(P):
    m=collections.defaultdict(set)
    for f,s in P: m[f].add(s)
    E=collections.Counter()
    for f,s in m.items():
        s=sorted(s)
        for i in range(len(s)):
            for j in range(i+1,len(s)): E[(s[i],s[j])]+=1
    return E
obs=cooc(pairs)
rng=random.Random(3); secs=[s for _,s in pairs]; famcol=[f for f,_ in pairs]
sims=collections.defaultdict(list)
for _ in range(300):
    rng.shuffle(secs); E=cooc(list(zip(famcol,secs)))
    for k in obs: sims[k].append(E.get(k,0))
out=[]
for k,v in obs.items():
    m=np.mean(sims[k]); sd=np.std(sims[k]) or 1
    out.append(dict(a=k[0],b=k[1],n=v,vart=round(float(m),1),lift=round(v/m,2) if m else None,z=round(float((v-m)/sd),1)))
out.sort(key=lambda x:-x['z'])
for o in out[:15]: print(o)
print('...');
for o in out[-6:]: print(o)
json.dump(out,open('/home/claude/work/net/agazati_halo_lift.json','w'),ensure_ascii=False,indent=1)
# lakás–üzlet párok azonos teljes névvel
byp=collections.defaultdict(list)
for r in rows:
    if r['person'] and r['lat']: byp[tuple(r['person'])].append(r)
pairs=[]
for k,v in byp.items():
    bs=[b for b in v if b['sec'] and not b['lakas']]; hs=[h for h in v if h['lakas']]
    if len(v)<=4:
        for b in bs:
            for h in hs:
                d=math.hypot((b['lon']-h['lon'])*KX,(b['lat']-h['lat'])*KY)
                pairs.append(dict(nev=b['nev'],sec=b['sec'],biz=[b['lon'],b['lat']],home=[h['lon'],h['lat']],biz_ker=b['ker'],home_ker=h['ker'],d=round(d)))
print('par',len(pairs),'median tav',np.median([p['d'] for p in pairs]))
bs=collections.defaultdict(list)
for p in pairs: bs[p['sec']].append(p['d'])
for s,v in sorted(bs.items(),key=lambda x:-len(x[1])): print(s,len(v),int(np.median(v)))
tr=collections.Counter((p['biz_ker'],p['home_ker']) for p in pairs); print(tr.most_common(12))
json.dump(pairs,open('/home/claude/work/net/lakas_uzlet_parok.json','w'),ensure_ascii=False)
import json,math,pickle,collections
import numpy as np, networkx as nx
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.5})
INK='#3d362e'; BG='#f6f3ec'
OUT='/tmp/o44/abrak/'
L=json.load(open('/home/claude/work/net/agazati_halo_lift.json'))
F=json.load(open('/home/claude/work/net/agazati_halo.json'))
nf=collections.Counter(s for f,ss in F['csaladok'].items() for s in ss)
short={'Mérnöki, műszaki és üzleti szolgáltatás':'Mérnöki, üzleti szolg.','Jog, közigazgatás, hatóság':'Jog, közigazgatás','Élelmiszeripar és -kereskedelem':'Élelmiszer','Kereskedelem (vegyes, nagy-, bizományi)':'Kereskedelem','Mezőgazdaság, bánya, energia, nyersanyag':'Mezőgazd., bánya, energia','Oktatás, kultúra, egyház, egyesület':'Oktatás, kultúra','Vendéglátás, szálloda, szórakozás':'Vendéglátás','Papír, nyomda, sajtó, könyv':'Papír, nyomda','Közlekedés, jármű, szállítás':'Közlekedés','Elektromos ipar, rádió, telefon':'Villamosipar','Gép-, vas- és fémipar':'Gép-, vas-, fémipar','Pénzügy, bank, biztosítás':'Pénzügy, bank','Textil, ruházat, divat':'Textil, ruházat','Építőipar, építőanyag':'Építőipar','Vegyipar, olaj, festék':'Vegyipar','Fa- és bútoripar':'Fa-, bútoripar','Bőr- és cipőipar':'Bőr, cipő','Személyi szolgáltatás':'Személyi szolg.','Egészségügy':'Egészségügy'}
G=nx.Graph()
for s,n in nf.items():
    if s in short: G.add_node(s,n=n)
for e in L:
    if e['z']>=2 and e['n']>=5 and e['a'] in G and e['b'] in G: G.add_edge(e['a'],e['b'],w=e['lift'],z=e['z'],n=e['n'])
G.remove_nodes_from([n for n in list(G) if G.degree(n)==0])
ORD=['Jog, közigazgatás, hatóság','Egészségügy','Mérnöki, műszaki és üzleti szolgáltatás','Építőipar, építőanyag','Fa- és bútoripar','Gép-, vas- és fémipar','Elektromos ipar, rádió, telefon','Bőr- és cipőipar','Vegyipar, olaj, festék','Személyi szolgáltatás','Textil, ruházat, divat','Mezőgazdaság, bánya, energia, nyersanyag','Élelmiszeripar és -kereskedelem','Kereskedelem (vegyes, nagy-, bizományi)','Pénzügy, bank, biztosítás','Papír, nyomda, sajtó, könyv']
ORD=[o for o in ORD if o in G]+[n for n in G if n not in ORD]
pos={n:(math.cos(2*math.pi*i/len(ORD)+math.pi/2),math.sin(2*math.pi*i/len(ORD)+math.pi/2)) for i,n in enumerate(ORD)}
fig,ax=plt.subplots(figsize=(9,7.2)); fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
for a,b,d in G.edges(data=True):
    ax.plot([pos[a][0],pos[b][0]],[pos[a][1],pos[b][1]],color='#c4876a',lw=0.8+1.2*min(d['z'],6),alpha=0.55,solid_capstyle='round',zorder=1)
    mx,my=(pos[a][0]+pos[b][0])/2,(pos[a][1]+pos[b][1])/2
    ax.text(mx,my,f"{d['w']:.1f}×",fontsize=7,color='#8a5a44',ha='center',va='center',zorder=3,path_effects=[pe.withStroke(linewidth=2.5,foreground=BG)])
for n,d in G.nodes(data=True):
    ax.scatter(*pos[n],s=60+d['n']*3.2,color='#8fbcef',edgecolor='white',linewidth=1.5,zorder=2,path_effects=[pe.withSimplePatchShadow(offset=(1.5,-1.5),alpha=.3)])
    x,y=pos[n]; ax.text(x*1.2,y*1.2,f"{short[n]}\n({d['n']} család)",ha='center',va='center',fontsize=8,color=INK,zorder=4,path_effects=[pe.withStroke(linewidth=3,foreground=BG)])
ax.axis('off'); ax.set_xlim(-1.5,1.5); ax.set_ylim(-1.4,1.35); ax.set_aspect(1)
ax.set_title('Családi kapcsolatok az ágazatok között, 1929\nmely ágazatokban fordul elő ugyanaz a (ritka) családnév a vártnál gyakrabban?',loc='left',fontsize=11,color=INK)
fig.text(0.02,0.015,'Él: legalább 5 közös család és z ≥ 2 a véletlen (300-szoros keverés) mellett; a szám a megfigyelt/várt arány. \nCsak legfeljebb 6 tételben előforduló családnevek (névazonosság-szűrés).',fontsize=7,color='#7d7468')
fig.tight_layout(rect=(0,0.03,1,1)); fig.savefig(OUT+'044_abra1_agazati_csaladhalo.png',dpi=170,facecolor=BG); plt.close()
# --- térkép: tulajdonosok/vezetők lakása + lakás–üzlet vonalak
d=pickle.load(open('/home/claude/work/geo38/alap.pkl','rb')); KX,KY=d['KX'],d['KY']
P=lambda lon,lat:((lon-19.05)*KX,(lat-47.5)*KY)
R=json.load(open('/home/claude/work/net/rows.json'))['rows']
H=[r for r in R if r['lat'] and r['person'] and not r['szervezet'] and (r['lakas'] or not r['sec'])]
O=[r for r in H if r['own']]
pairs=json.load(open('/home/claude/work/net/lakas_uzlet_parok.json'))
def base(ax):
    ax.set_facecolor(BG)
    for p in getattr(d['duna'],'geoms',[d['duna']]): x,y=p.exterior.xy; ax.fill(x,y,color='#cfe2ec',zorder=1)
    for k,w in {'trunk':1.4,'primary':1,'secondary':.5}.items():
        for l in getattr(d['roads'][k],'geoms',[d['roads'][k]]): x,y=l.xy; ax.plot(x,y,color='white',lw=w,zorder=2)
    ax.set_xlim(-6000,8000); ax.set_ylim(-5500,6500); ax.set_aspect(1); ax.set_xticks([]); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]
fig,(a1,a2)=plt.subplots(1,2,figsize=(13,6.8)); fig.patch.set_facecolor(BG)
base(a1); hx=np.array([P(r['lon'],r['lat']) for r in H]); ox=np.array([P(r['lon'],r['lat']) for r in O])
a1.scatter(hx[:,0],hx[:,1],s=2,color='#c9c2b4',linewidths=0,zorder=3,label=f'minden magánelőfizető ({len(H)})')
a1.scatter(ox[:,0],ox[:,1],s=9,color='#e07a5f',edgecolor='white',linewidths=.3,zorder=4,label=f'tulajdonos, igazgató, nagykereskedő stb. ({len(O)})')
a1.legend(loc='lower left',fontsize=7.5,frameon=False)
a1.set_title('A) Üzlettulajdonosok és vezetők lakásai\nVI. kerület 1,2× (p<0,01); I. kerület 0,58×, II. kerület 0,66× (p<0,01)',loc='left',fontsize=9.5,color=INK)
base(a2)
for p in pairs:
    x0,y0=P(*p['home']); x1,y1=P(*p['biz'])
    a2.annotate('',xy=(x1,y1),xytext=(x0,y0),arrowprops=dict(arrowstyle='-|>',color='#5b8fc9',lw=.8,alpha=.65,mutation_scale=6),zorder=4)
hx2=np.array([P(*p['home']) for p in pairs]); bx2=np.array([P(*p['biz']) for p in pairs])
a2.scatter(hx2[:,0],hx2[:,1],s=10,color='#f3cf7e',edgecolor='#8a6d2b',linewidths=.4,zorder=5,label='lakás')
a2.scatter(bx2[:,0],bx2[:,1],s=10,color='#8fbcef',edgecolor='#2a5d94',linewidths=.4,zorder=5,label='üzlet, iroda, rendelő')
a2.legend(loc='lower left',fontsize=7.5,frameon=False)
a2.set_title(f'B) Lakás → munkahely: {len(pairs)} azonos nevű pár\nmedián távolság {int(np.median([p["d"] for p in pairs]))} m; a leggyakoribb irány V. ↔ VI. kerület',loc='left',fontsize=9.5,color=INK)
fig.text(0.01,0.01,'Lakás: kifejezetten „lakása” megjelölésű tétel, vagy szaknévsorban nem szereplő magánszemély. Tulajdonos/vezető: a foglalkozás-megjelölés alapján (tul., gyáros, nagykeresk., igazgató, cégvezető, beltag, bankár).',fontsize=7,color='#7d7468')
fig.tight_layout(rect=(0,0.03,1,1)); fig.savefig(OUT+'044_abra2_lakas_munkahely_terkep.png',dpi=160,facecolor=BG); plt.close()
# --- oszlop: távolság ágazatonként
bs=collections.defaultdict(list)
for p in pairs: bs[p['sec']].append(p['d'])
it=sorted([(s,np.median(v),len(v)) for s,v in bs.items() if len(v)>=9],key=lambda x:x[1])
fig,ax=plt.subplots(figsize=(7.5,3.6)); fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
ax.barh([short.get(s,s) for s,_,_ in it],[m for _,m,_ in it],color='#8fbcef',height=.6)
for i,(s,m,n) in enumerate(it): ax.text(m+40,i,f'{int(m)} m (n={n})',va='center',fontsize=8,color=INK)
ax.set_xlabel('lakás és munkahely távolsága, medián (m)'); [ax.spines[k].set_visible(False) for k in ('top','right')]
ax.set_title('Milyen messze laktak a munkahelyüktől? (azonos nevű lakás–üzlet párok, 1929)',loc='left',fontsize=10,color=INK)
fig.tight_layout(); fig.savefig(OUT+'044_abra3_lakas_munkahely_tavolsag.png',dpi=160,facecolor=BG); plt.close()
print('ok',G.number_of_nodes(),G.number_of_edges())
