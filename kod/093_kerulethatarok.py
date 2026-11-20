# 093 – korabeli kerülethatárok évenként: mai városrészek (OSM admin_level 10) hozzárendelése a telefonkönyvi kerületjelek többsége szerint
# 1950: a mai kerületek (OSM admin_level 9), a XXIII. a XX.-ba visszaolvasztva. 1950 előtt: levágás az 1910-es városhatárral (MTA 1870–1910 projekt).
import json, collections, shapefile, csv, re, sys
from shapely.geometry import shape, Point, mapping
from shapely.ops import unary_union, transform
from shapely.strtree import STRtree
from pyproj import Transformer
TR=Transformer.from_crs(3857,4326,always_xy=True).transform
K='/mnt/user-data/uploads/_admin_HUN/kozighatarok/'; M='/mnt/user-data/uploads/1870-1910 MTA projekt/MO_Telepules'
def rd(p,enc='utf-8'):
    r=shapefile.Reader(p,encoding=enc,encodingErrors='replace'); return [(rec,transform(TR,shape(s.__geo_interface__)).buffer(0)) for rec,s in zip(r.records(),r.shapes())]
VR=rd(K+'admin10'); KER=rd(K+'admin9')
r=shapefile.Reader(M,encoding='utf-8',encodingErrors='replace'); BP1910=transform(TR,shape(r.shape(5256).__geo_interface__)).buffer(0)
ROM=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX','XXI','XXII','XXIII']
def pts(ev):
    out=[]
    if ev==1929:
        for t in json.load(open('/home/claude/work/site/data/elofizetok_1929.json'))['tetelek']:
            m=re.match(r'^([IVX]+)\.',t[4] or '')
            if m and t[8]==1: out.append((t[0],t[1],m.group(1)))
        return out
    f={1906:'/home/claude/w06/tetelek_1906_geo.json',1917:'/home/claude/w17/tetelek_1917_geo.json',1936:'/home/claude/w36/tetelek_1936_geo.json',1948:'/home/claude/w48/tetelek_1948_geo.json',1949:'/home/claude/w49/tetelek_1949_geo.json'}[ev]
    for t in json.load(open(f)):
        if t.get('lat') and t.get('kerulet') and t.get('geo_pontossag')=='hazszam' and t.get('szakasz','budapest')=='budapest':
            out.append((t['lon'],t['lat'],t['kerulet']))
    return out
BUDA_K={'I','II','III','XI','XII','XXII'}
BUDA=unary_union([g for rec,g in KER if rec[0].split('.')[0] in BUDA_K])
def oldal_ok(x,y,k):   # Duna-oldal ellenőrzés: budai kerületjel csak budai ponton, pesti csak pestin (OCR-/geokódolási tévesztések kiszűrése)
    return (k in BUDA_K)==BUDA.contains(Point(x,y))
def epit(ev):
    P=[p for p in pts(ev) if oldal_ok(*p)]; geoms=[Point(x,y) for x,y,_ in P]; tree=STRtree(geoms)
    cells=[]
    for rec,g in VR:
        c=g.intersection(BP1910)
        if c.area<g.area*0.05 or c.is_empty: continue
        idx=tree.query(c,predicate='contains'); cnt=collections.Counter(P[i][2] for i in idx)
        cells.append(dict(nev=rec[0],g=c,cnt=cnt))
    # hozzárendelés: többség (≥3 pont), különben a szomszédos, már besorolt városrészek többsége
    for c in cells:
        n=sum(c['cnt'].values()); t=c['cnt'].most_common(1)[0][1]/n if n else 0
        c['ker']=c['cnt'].most_common(1)[0][0] if (n>=8 and t>=0.6) or (n>=25 and t>=0.45) else None   # ritka vagy zajos városrész: szomszédok döntenek
        c['tiszt']=round(t,2) if n else None; c['n']=n
    for _ in range(10):
        for c in cells:
            if c['ker']: continue
            nb=collections.Counter(d['ker'] for d in cells if d['ker'] and d['g'].buffer(1e-6).intersects(c['g']))
            if nb: c['ker']=nb.most_common(1)[0][0]; c['becsult']=1
    # elszigetelt szigetek: ha egy kevés pontú városrész körül egyetlen szomszéd sincs a saját kerületéből, a szomszédok többsége dönt
    for _ in range(3):
        for c in cells:
            nb=[d for d in cells if d is not c and d['ker'] and d['g'].buffer(1e-6).intersects(c['g'])]
            if nb and c['ker'] not in {d['ker'] for d in nb} and c['n']<60:
                c['ker']=collections.Counter(d['ker'] for d in nb).most_common(1)[0][0]; c['becsult']=1
    F=[]
    by=collections.defaultdict(list)
    for c in cells:
        if c['ker']: by[c['ker']].append(c)
    for k in sorted(by,key=lambda x:ROM.index(x) if x in ROM else 99):
        g=unary_union([c['g'] for c in by[k]]).simplify(0.00005)
        vegyes=[f"{c['nev']} ({int(100*c['tiszt'])}%)" for c in by[k] if c['tiszt'] is not None and c['tiszt']<0.8 and c['n']>=10]
        rp=g.representative_point(); F.append(dict(type='Feature',properties=dict(kerulet=k,ev=ev,lp=[round(rp.x,5),round(rp.y,5)],varosresz=[c['nev'] for c in by[k]],vegyes=vegyes,
             modszer='mai városrészek (OSM) a telefonkönyvi kerületjelek többsége szerint; városhatár 1910 (MTA)'),geometry=mapping(g)))
    return F,cells
def ev1950():
    by=collections.defaultdict(list)
    for rec,g in KER:
        k=rec[0].split('.')[0]; by['XX' if k=='XXIII' else k].append(g)
    return [dict(type='Feature',properties=dict(kerulet=k,ev=1950,lp=[round(unary_union(v).representative_point().x,5),round(unary_union(v).representative_point().y,5)],modszer='mai kerülethatárok (OSM); a XXIII. (1994) a XX.-ba visszaolvasztva'),geometry=mapping(unary_union(v).simplify(0.00005))) for k,v in sorted(by.items(),key=lambda x:ROM.index(x[0]))]
if __name__=='__main__':
    OUT='/home/claude/work/site/data/'; rep={}
    for ev in (1906,1917,1929,1936,1948,1949):
        F,cells=epit(ev); json.dump(dict(type='FeatureCollection',features=F),open(OUT+f'keruletek_{ev}.json','w'),ensure_ascii=False)
        rep[ev]=dict(kerulet=len(F),varosresz=len(cells),becsult=sum(1 for c in cells if c.get('becsult')),vegyes=[v for f in F for v in f['properties']['vegyes']])
    json.dump(dict(type='FeatureCollection',features=ev1950()),open(OUT+'keruletek_1950.json','w'),ensure_ascii=False)
    print(json.dumps(rep,ensure_ascii=False,indent=0))
