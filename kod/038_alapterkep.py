import json,math,csv,collections,random
import numpy as np
from shapely.geometry import LineString,Polygon,MultiPolygon,Point,mapping,shape
from shapely.ops import polygonize,unary_union
from scipy.spatial import Voronoi,cKDTree
U='/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/osm/'
KX=111320*math.cos(math.radians(47.5)); KY=110540
def P(lon,lat): return ((lon-19.05)*KX,(lat-47.5)*KY)
def lines(el):
    out=[]
    if el['type']=='way' and 'geometry' in el: out.append([P(g['lon'],g['lat']) for g in el['geometry']])
    if el['type']=='relation':
        for m in el.get('members',[]):
            if m.get('geometry') and m.get('role') in ('outer','inner',''): out.append([P(g['lon'],g['lat']) for g in m['geometry']])
    return [LineString(l) for l in out if len(l)>=2]
D=json.load(open(U+'038_duna.json'))['elements']
wl,il=[],[]
for e in D:
    t=e.get('tags',{})
    (il if t.get('place')=='island' else wl).extend(lines(e))
water=unary_union(list(polygonize(unary_union(wl))))
isl=unary_union(list(polygonize(unary_union(il)))) if il else None
duna=water.difference(isl) if isl else water
duna=unary_union([g for g in getattr(duna,'geoms',[duna]) if g.area>2e5]).simplify(8)
R=json.load(open(U+'038_utak.json'))['elements']
roads={'trunk':[],'primary':[],'secondary':[]}
for e in R:
    h=e.get('tags',{}).get('highway');
    if h in roads: roads[h]+= [l.simplify(5) for l in lines(e)]
for k in roads: roads[k]=unary_union(roads[k])
# 1929-es kerülethatárok becslése: Voronoi a geokódolt címekből
ROM=['I','II','III','IV','V','VI','VII','VIII','IX','X']
pts=[];lab=[]
for r in csv.DictReader(open('/mnt/user-data/outputs/AI_BP_TELEFON/05_geokodolas/035_BPTEL_1929-05_geokodolt.csv',encoding='utf-8-sig'),delimiter=';'):
    if r['kerulet'] in ROM and r['geo_lat'] and r['geo_pontossag'].startswith('hazszam') and r['telepules'] in ('','Budapest'):
        pts.append(P(float(r['geo_lon']),float(r['geo_lat']))); lab.append(r['kerulet'])
pts=np.array(pts); lab=np.array(lab)
_,u=np.unique(np.round(pts),axis=0,return_index=True); pts=pts[u]; lab=lab[u]
T=cKDTree(pts); _,nn=T.query(pts,k=9)
keep=np.array([ (lab[n[1:]]==lab[i]).mean()>=0.5 for i,n in enumerate(nn)])
pts=pts[keep]; lab=lab[keep]
print('pontok',len(pts))
V=Voronoi(pts)
hull=unary_union([Point(p).buffer(300,8) for p in pts[::2]]).buffer(600).buffer(-800)
cells=collections.defaultdict(list)
for i,ri in enumerate(V.point_region):
    reg=V.regions[ri]
    if -1 in reg or not reg: continue
    cells[lab[i]].append(Polygon(V.vertices[reg]))
ker={}
for k,ps in cells.items():
    g=unary_union(ps).intersection(hull)
    parts=sorted(getattr(g,'geoms',[g]),key=lambda x:-x.area)
    big=[p for p in parts if p.area>=0.15*parts[0].area]
    ker[k]=unary_union(big).buffer(120).buffer(-120).simplify(30)
# kerületek kiterjesztése a Dunára (a határ a folyó közepén) – csak rajzoláshoz vágjuk a vízzel
for k in ker: ker[k]=ker[k].difference(duna)
def tojs(g):
    def inv(c): return [[round(x/KX+19.05,6),round(y/KY+47.5,6)] for x,y in c]
    return mapping(g)
import pickle
pickle.dump(dict(hull=hull,duna=duna,roads=roads,ker=ker,KX=KX,KY=KY),open('/home/claude/work/geo38/alap.pkl','wb'))
# GeoJSON WGS84
from shapely.ops import transform
inv=lambda x,y,z=None:(x/KX+19.05,y/KY+47.5)
fc=lambda feats:{'type':'FeatureCollection','features':feats}
json.dump(fc([{'type':'Feature','properties':{'nev':'Duna'},'geometry':mapping(transform(inv,duna))}]),open('/home/claude/work/geo38/038_duna.geojson','w'))
json.dump(fc([{'type':'Feature','properties':{'kategoria':k},'geometry':mapping(transform(inv,g))} for k,g in roads.items()]),open('/home/claude/work/geo38/038_foutak_osm.geojson','w'))
json.dump(fc([{'type':'Feature','properties':{'kerulet_1929':k,'modszer':'Voronoi becslés a 035-ös házszámpontos címekből'},'geometry':mapping(transform(inv,g))} for k,g in ker.items()]),open('/home/claude/work/geo38/038_keruletek_1929_becsult.geojson','w'))
print({k:round(g.area/1e6,2) for k,g in ker.items()}, round(duna.area/1e6,2))
