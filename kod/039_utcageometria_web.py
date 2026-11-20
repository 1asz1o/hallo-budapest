import json,csv,collections,math
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import LineString,MultiLineString,mapping
from shapely.ops import linemerge,unary_union
KX=111320*math.cos(math.radians(47.5)); KY=110540
P=lambda lon,lat:((lon-19.05)*KX,(lat-47.5)*KY)
W=json.load(open('/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/osm/budapest_utcak.json'))['elements']
byname=collections.defaultdict(list)
for w in W:
    n=w.get('tags',{}).get('name')
    if n and 'geometry' in w: byname[n].append(np.array([P(g['lon'],g['lat']) for g in w['geometry']]))
A=list(csv.DictReader(open('/mnt/user-data/outputs/AI_BP_TELEFON/07_szaknevsor/037_BPTEL_1929-05_tetelek_v27_agazattal.csv',encoding='utf-8-sig'),delimiter=';'))
el=json.load(open('data/elofizetok_1929.json'))
pos={t[9]:i for i,t in enumerate(el['tetelek'])}
grp=collections.defaultdict(list); mai=collections.defaultdict(collections.Counter)
for a in A:
    if a['id'] in pos and a['utca']:
        k=(a['kerulet'] or a['telepules'],a['utca']); grp[k].append(pos[a['id']]); mai[k][a['geo_mai_utca']]+=1
feats=[];sid={}
inv=lambda x,y:[round(x/KX+19.05,5),round(y/KY+47.5,5)]
nosm=0
for j,(k,ids) in enumerate(sorted(grp.items(),key=lambda x:-len(x[1]))):
    pts=np.array([P(el['tetelek'][i][0],el['tetelek'][i][1]) for i in ids]); T=cKDTree(pts)
    m=mai[k].most_common(1)[0][0]; segs=[]
    for arr in byname.get(m,[]):
        dd,_=T.query(arr)
        if dd.min()<120: segs.append(LineString(arr))
    if segs:
        u=unary_union(segs); g=(linemerge(u) if u.geom_type=='MultiLineString' else u).simplify(4)
    else:
        nosm+=1
        if len(pts)<2 or np.ptp(pts,0).max()<20: g=None
        else:
            c=pts-pts.mean(0); v=np.linalg.svd(c,full_matrices=False)[2][0]; o=np.argsort(c@v)
            g=LineString(pts[o]).simplify(15)
    for i in ids: sid[i]=j
    if g is None or g.is_empty: continue
    lines=[list(g.coords)] if g.geom_type=='LineString' else [list(l.coords) for l in g.geoms]
    feats.append({'type':'Feature','id':j,'properties':{'id':j,'nev':k[1],'ker':k[0],'mai':m,'n':len(ids),'osm':bool(segs)},
                  'geometry':{'type':'MultiLineString','coordinates':[[inv(x,y) for x,y in l] for l in lines]}})
json.dump({'type':'FeatureCollection','features':feats},open('data/utcak_1929.geojson','w'),ensure_ascii=False,separators=(',',':'))
for i,t in enumerate(el['tetelek']): t.append(sid.get(i,-1))
el['mezok'].append('utca_id')
json.dump(el,open('data/elofizetok_1929.json','w'),ensure_ascii=False,separators=(',',':'))
print('utcak',len(grp),'geometria',len(feats),'osm nelkul',nosm)
