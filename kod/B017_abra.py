import json, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
O='/home/claude/b017/out/'; r=json.load(open(O+'B017_eredmenyek.json')); o=pd.read_csv(O+'B017_tarsadalmi_helyzet_osszevetes.csv')
fig,(a,b)=plt.subplots(1,2,figsize=(14,6.2),gridspec_kw=dict(width_ratios=[1.35,1]))
lab=[];vals=[]
for ev in ('1920','1930','1941'):
    p=r['tarsadalmi_helyzet_nsz'][ev]; lab.append(f'Népszámlálás {ev}\n(keresők)'); vals.append([p['onallo_pct'],p['tisztviselo_pct'],p['munkas_pct']])
sh={'1919–1920':'1919–1920','1921–1932':'1921–1932','1933–1944':'1933–1944','1945–1949 népbíróság':'1945–49\nnépbíróság','1945–1949 államrend (1946:VII.)':'1945–49\n1946:VII.','1950–1956':'1950–1956'}
for _,x in o[o.csoport=='politikai'].iterrows(): lab.append('Polit. vádlottak\n'+sh[x.korszak]); vals.append([x.onallo_pct,x.tisztviselo_pct,x.munkas_pct])
col=['#c98b2b','#3f6e9e','#7a7a7a']; nm=['önálló','tisztviselő, értelmiségi','munkás, alkalmazott, segédszemélyzet']
y=list(range(len(lab)))[::-1]; left=[0]*len(lab)
for i in range(3):
    v=[w[i] for w in vals]; a.barh(y,v,left=left,color=col[i],label=nm[i],edgecolor='white')
    for yy,l,vv in zip(y,left,v):
        if vv>=6: a.text(l+vv/2,yy,f'{vv:.0f}',ha='center',va='center',color='white',fontsize=9)
    left=[l+vv for l,vv in zip(left,v)]
a.set_yticks(y); a.set_yticklabels(lab,fontsize=8.5); a.set_xlim(0,100); a.set_xlabel('%')
a.axhline(y[2]-0.5,color='black',lw=0.8)
a.legend(loc='upper center',bbox_to_anchor=(0.5,-0.09),ncol=3,fontsize=8.5,frameon=False)
a.set_title('A) Társadalmi helyzet: budapesti keresők és politikai vádlottak',fontsize=10.5,loc='left')
t=r['kerulet']['1945–1949 politikai']; s=r['kerulet_tarsadalom_1930']
for k,v in t.items():
    b.scatter(s[k]['kozszolg'],v[2],s=v[1]/600,color='#8c2d2d',alpha=.7); b.annotate(k,(s[k]['kozszolg'],v[2]),xytext=(5,3),textcoords='offset points',fontsize=9)
b.set_xlabel('Közszolgálati és szabadfoglalkozású keresők aránya, 1930 (%)'); b.set_ylabel('Politikai vádlott 1000 lakosra (1930-as népesség)')
b.set_title(f"B) 1945–1949: politikai vádlottak kerületenként (r = {r['korrelacio']['1945–1949 politikai']['kozszolg']})",fontsize=10.5,loc='left')
b.grid(alpha=.3)
fig.text(0.01,0.005,'Források: KSH 1920/1930/1941. évi népszámlálás (Hungaricana NEDA); BFL büntetőügyek adatbázisa. Nyugdíjasok, tőkepénzesek, tanulók, mezőgazdasági és be nem sorolható foglalkozások nélkül. Pontméret: kerület népessége.',fontsize=7.5)
plt.tight_layout(rect=(0,0.03,1,1)); plt.savefig(O+'B017_abra_nepszamlalasi_keret.png',dpi=150)
