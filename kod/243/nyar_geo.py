
import pandas as pd, re, os, numpy as np, unicodedata, json, shapefile
R=r'C:\Users\ffuk\Downloads\AI_BP_TELEFON'; G=os.path.join(R,'05_geokodolas','N016_v2')
def sa(s): return ''.join(c for c in unicodedata.normalize('NFD',str(s)) if unicodedata.category(c)!='Mn')
SUFF={'utcza','utca','ut','u','uto','ter','tere','korut','krt','sor','lejto','setany','fasor','koz','rakpart','part','dulo','dlo','utja','ucza','uteza','utczai','ut.','hegy','hegyi','liget','ter.','kert','telep','tanya','dulo','dűlő'}
SUFF.discard('hegy'); SUFF.discard('hegyi'); SUFF.discard('liget'); SUFF.discard('kert'); SUFF.discard('telep')
def skey(st):
    s=sa(str(st).lower()); s=re.sub(r'[^a-z ]',' ',s); toks=[t for t in s.split() if t not in SUFF and len(t)>0]
    k=''.join(toks)
    k=re.sub(r'(utcza|utca|uteza|ucza|korut|rakpart|setany|fasor|lejto)$','',k)
    return k
def g(x):
    try: return float(x)
    except: return np.nan
recs=[]
def add(ker,utca,hsz,lat,lon,src):
    if not isinstance(utca,str) or np.isnan(lat) or np.isnan(lon): return
    k=skey(utca)
    if len(k)<3: return
    h=re.match(r'\d+',str(hsz) if isinstance(hsz,str) else '')
    recs.append((str(ker).strip().upper() if isinstance(ker,str) else '',k,h.group(0) if h else '',lat,lon,src))
for f,kc,uc,hc in [('035_BPTEL_1929-05_geokodolt_N016.csv','kerulet','utca','hazszam'),('075_BPTEL_1917_geokodolt_N016.csv','kerulet','utca','hsz'),('068_BPTEL_1906-11_geokodolt_N016.csv','kerulet','utca','hsz'),
                    ('077_BPTEL_1948_geokodolt_N016.csv',None,None,None),('077_BPTEL_1936_geokodolt_N016.csv',None,None,None)]:
    d=pd.read_csv(os.path.join(G,f),sep=';',dtype=str,encoding='utf-8-sig')
    la=d['lat_N016'].map(g).fillna(d[[c for c in ['geo_lat','lat'] if c in d][0]].map(g)); lo=d['lon_N016'].map(g).fillna(d[[c for c in ['geo_lon','lon'] if c in d][0]].map(g))
    if kc:
        for k,u,h,a,b in zip(d[kc],d[uc],d[hc],la,lo): add(k,u,h,a,b,f[:4])
    else:
        cc='cim' if 'cim' in d else 'utca'
        for k,c,a,b in zip(d['kerulet'],d[cc],la,lo):
            if not isinstance(c,str): continue
            m=re.match(r'\s*(.*?)[\s,]+(\d+[a-z/]*)?\.?\s*$',c)
            if m: add(k,m.group(1),m.group(2) or '',a,b,f[:4])
S=pd.DataFrame(recs,columns=['ker','sk','hsz','lat','lon','src'])
EX=S.groupby(['sk','hsz'])[['lat','lon']].median()
EXK=S.groupby(['ker','sk','hsz'])[['lat','lon']].median()
ST=S.groupby(['sk'])[['lat','lon']].median(); STN=S.groupby('sk').size()
STK=S.groupby(['ker','sk'])[['lat','lon']].median()
# település-gazetteer (MTA 1870-1910 központi pontok, EOV/HD72?) és OSM place
def shp_points(p):
    r=shapefile.Reader(p, encoding='utf-8', encodingErrors='replace'); f=[x[0] for x in r.fields[1:]]
    out=[]
    for sr in r.iterShapeRecords():
        if not sr.shape.points: continue
        x,y=sr.shape.points[0]; out.append(dict(zip(f,sr.record),_x=x,_y=y))
    return pd.DataFrame(out)
P=shp_points(r'C:\_GIS\_admin_HUN\kozighatarok\place.shp')
print(P.columns.tolist()[:12], P[['_x','_y']].describe().loc[['min','max']].to_dict())
BP=shp_points(r'C:\_GIS\_admin_HUN\kozighatarok\bpplace.shp')
print(BP.columns.tolist()[:12], len(BP), BP.head(3).to_dict('records'))
print(len(S),'utcapont;', S.sk.nunique(),'utcakulcs')
