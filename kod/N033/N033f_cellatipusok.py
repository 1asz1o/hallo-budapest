# N033f – az 1929-es 500 m-es övezettípus-cellák újraszámolása a javított helyekkel.
# A típusrendszer (hat típus profil-középpontja, neve, színe) rögzített: az eredeti (038) cellák Hellinger-középpontjai.
# A cellák profilja az új helyekből készül, típusuk a legközelebbi középpont. (Az újraklaszterezés a 1,4%-os helyváltozásra is
# a cellák negyedét sorolná azonos típusba, ezért a típusokat rögzített referenciaprofilként kezeljük; a honlap már jelzi az instabilitást.)
import csv, json, math, collections, numpy as np
W='/home/claude/N033/w/site/data/'
OLD=json.load(open(W+'cellatipusok_500m_eredeti.json'))['features']
SEC=sorted({s for f in OLD for s in f['properties']['profil']})
def hell(c): v=np.array([c.get(s,0) for s in SEC],float); return np.sqrt(v/v.sum())
K=sorted({f['properties']['tipus'] for f in OLD})
CEN=np.array([np.mean([hell(f['properties']['profil']) for f in OLD if f['properties']['tipus']==k],0) for k in K])
tip=lambda c: K[int(np.argmin(((CEN-hell(c))**2).sum(1)))]
chk=np.mean([tip(f['properties']['profil'])==f['properties']['tipus'] for f in OLD])
R=[r for r in csv.DictReader(open('/home/claude/N033/N033_037_BPTEL_1929_szaknevsor_tetelek_v2.csv',encoding='utf-8-sig'),delimiter=';') if r['geo_lat'] and r['agazat']!='Besorolatlan']
LAT0=47.5; KX=111320*math.cos(math.radians(LAT0)); KY=110540
C=collections.defaultdict(collections.Counter)
for r in R: C[(int((float(r['geo_lon'])-18.9)*KX//500),int((float(r['geo_lat'])-47.35)*KY//500))][r['agazat']]+=1
feat=[]
for (cx,cy),c in sorted(C.items()):
    n=sum(c.values())
    if n<30: continue
    x0=18.9+cx*500/KX; y0=47.35+cy*500/KY; x1=x0+500/KX; y1=y0+500/KY
    bb=[round(x0,6),round(y0,6),round(x1,6),round(y1,6)]
    feat.append({'type':'Feature','properties':{'tipus':tip(c),'tetelek':n,'profil':dict(c.most_common()),'bb':bb},
                 'geometry':{'type':'Polygon','coordinates':[[[bb[0],bb[1]],[bb[2],bb[1]],[bb[2],bb[3]],[bb[0],bb[3]],[bb[0],bb[1]]]]}})
json.dump({'type':'FeatureCollection','features':feat},open(W+'cellatipusok_500m.json','w'),ensure_ascii=False,separators=(',',':'))
regi={tuple(f['properties']['bb']):f['properties']['tipus'] for f in OLD}
egy=sum(1 for f in feat if regi.get(tuple(f['properties']['bb']))==f['properties']['tipus']); koz=sum(1 for f in feat if tuple(f['properties']['bb']) in regi)
st=dict(cellak=len(feat),regi_cellak=len(OLD),kozos=koz,tipus_azonos=egy,kozeppont_proba_eredeti=round(float(chk),3))
json.dump(st,open('/home/claude/N033/N033f_cellatipusok_stat.json','w'),indent=1); print(st)
