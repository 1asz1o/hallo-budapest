# N031c – a honlap térképi pöttyeinek (elofizetok_<év>.json) párosítása a telefonkönyvi tételekkel
import json, pandas as pd, glob, re
D='/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/'
G={1906:'068_BPTEL_1906-11',1917:'075_BPTEL_1917',1929:'035_BPTEL_1929-05',1936:'077_BPTEL_1936',1945:'196_BPTEL_1945',1946:'196_BPTEL_1946',
   1947:'196_BPTEL_1947',1948:'077_BPTEL_1948',1949:'077_BPTEL_1949',1950:'077_BPTEL_1950'}
res={}
for ev,f in G.items():
    g=pd.read_csv(f'/home/claude/N016/geo_v2/{f}_geokodolt_N016.csv',sep=';',dtype=str,low_memory=False)
    g['i']=range(len(g))
    if ev!=1929: g['sid']=[f"{ev}-{int(o):04d}-{i:05d}" if str(o).isdigit() else None for o,i in zip(g.oldal,g.i)]
    else: g['oldal']=g['page']
    j=json.load(open(D+f'elofizetok_{ev}.json')); M=j['mezok']
    s=pd.DataFrame(j['tetelek'],columns=M)
    key='id' if ev==1929 else 'sid'
    m=s.merge(g,left_on='id',right_on=key,how='left',suffixes=('','_g'))
    hit=m['oldal'].notna()
    teleq=(m.tel.fillna('')==m.szam.fillna('')) if ev!=1929 else pd.Series([a.endswith(b) and b!='' for a,b in zip(m.tel.fillna(''),m.szam.fillna(''))],index=m.index)
    print(ev,len(s),'talált',hit.sum(),'tel egyezik',(hit&teleq).sum())
    res[ev]=m
pd.to_pickle(res,'pontok/parositas_nyers.pkl')
