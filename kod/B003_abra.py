import csv, json, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
G='/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/osm/'
S=[r for r in csv.DictReader(open('out/B003_ugy_szemely_geo.csv',encoding='utf-8-sig')) if r['lat'] and r['ev'].isdigit()]
def draw(ax):
    for f in json.load(open(G+'038_duna.geojson'))['features']:
        g=f['geometry']; polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']] if g['type']=='Polygon' else []
        for p in polys:
            xs,ys=zip(*p[0]); ax.fill(xs,ys,color='#cfe3f0',lw=0)
    for f in json.load(open(G+'038_keruletek_1929_becsult.geojson'))['features']:
        g=f['geometry']; polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
        for p in polys:
            xs,ys=zip(*p[0]); ax.plot(xs,ys,color='#888',lw=0.5)
panels=[('1919-es cselekmények miatti ügyek (főleg 1919–1921)', lambda r: r['kategoria']=='politikai_1919', '#b2182b'),
        ('1921–1944: politikai és sajtóügyek', lambda r: 1921<=int(r['ev'])<1945 and r['kategoria'] in ('politikai','sajto_becsulet'), '#2166ac'),
        ('1890–1944: köztörvényes (vagyon, személy, gazdasági)', lambda r: int(r['ev'])<1945 and r['kategoria'] in ('vagyon_elleni','szemely_elleni','gazdasagi'), '#4d4d4d'),
        ('1945–1949: népbíróság, igazolás', lambda r: 1945<=int(r['ev'])<1950 and r['kategoria']=='nepbirosag_igazolas', '#7b3294')]
fig,axs=plt.subplots(2,2,figsize=(13,14))
for ax,(t,fn,c) in zip(axs.flat,panels):
    draw(ax); pts=[(float(r['lon']),float(r['lat'])) for r in S if fn(r)]
    ax.scatter([p[0] for p in pts],[p[1] for p in pts],s=2,c=c,alpha=0.35,lw=0)
    ax.set_title(t+'\n(n = '+format(len(pts),',').replace(',',' ')+' vádlott lakóhelye)',fontsize=11)
    ax.set_xlim(18.95,19.20); ax.set_ylim(47.42,47.58); ax.set_aspect(1/0.675); ax.set_xticks([]); ax.set_yticks([])
fig.suptitle('Vádlottak lakóhelye a BFL büntetőügy-adatbázisa szerint (geokódolt címek)',fontsize=13)
fig.text(0.5,0.02,'Forrás: BFL Büntetőügyek adatbázis (Hungaricana); geokódolás a Halló, Budapest! telefonkönyvi címtárával. Kerülethatár: 1929, becsült.',ha='center',fontsize=8)
plt.tight_layout(rect=[0,0.03,1,0.97],h_pad=3); plt.savefig('out/B003_abra1_lakohelyek.png',dpi=130)
