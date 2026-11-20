# 034 – geokódolás: 1929-es címek -> koordináta (OSM címpontok + Budapest Időgép korabeli utcanévpontok)
import csv,json,re,math,collections,difflib,os,sys
import match_osm as m
TAB=os.environ.get('TAB','/mnt/user-data/outputs/AI_BP_TELEFON/04_adat_ocr/031_BPTEL_1929-05_tetelek_v26.csv')
IDO=os.environ.get('IDO','/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/idogep/034_idogep_talalatok.jsonl')
KONK=os.environ.get('KONK','/home/claude/work/geo/konkordancia_jelolt.tsv')
DST=os.environ.get('DST','/mnt/user-data/outputs/AI_BP_TELEFON/05_geokodolas/034_BPTEL_1929-05_geokodolt.csv')
def dist(a,b):
    la=math.radians((a[0]+b[0])/2); return math.hypot((a[0]-b[0])*111320,(a[1]-b[1])*111320*math.cos(la))
def q(u):
    for a,b in [(r'-u$',' utca'),(r'-út$',' út'),(r'-utca$',' utca'),(r'-krt$',' körút'),(r'-körút$',' körút'),(r'-tér$',' tér'),(r'-rkp$',' rakpart'),(r'-köz$',' köz'),(r'-sor$',' sor'),(r'-fasor$',' fasor'),(r'-lépcső$',' lépcső'),(r'-sétány$',' sétány'),(r'-dülő$',' dűlő'),(r'-dűlő$',' dűlő'),(r'-gát$',' gát'),(r'-tere$',' tere'),(r'-park$',' park'),(r'-liget$',' liget'),(r'-hegy$',' hegy'),(r'-mélyút$',' mélyút'),(r'-rakpart$',' rakpart')]:
        u=re.sub(a,b,u.strip())
    return u
# Időgép
IG={}
if os.path.exists(IDO):
    for l in open(IDO,encoding='utf-8'):
        d=json.loads(l); IG[d['q']]=d['r']
def igpts(name):
    res=IG.get(q(name)); 
    if not res: return None,[]
    k=m.nkey(q(name))
    for yr in (1937,1916,1908):
        p=[(r[3],r[2]) for r in res if r[0]==yr and m.nkey(r[1].replace('utcza','utca'))==k]
        if p: return yr,p
    return None,[]
# OSM streets by district
sp=collections.defaultdict(list)   # key -> [(lat,lon,d,hn)]
for (k,h),v in m.idx.items():
    for x in v: sp[k].append((x[0],x[1],x[2],h))
for k,v in m.streets.items():
    if k not in sp: sp[k]=[(x[0],x[1],x[2],'') for x in v]
KON={}
for r in csv.DictReader(open(KONK,encoding='utf-8'),delimiter='\t'): KON[(r['regi_kerulet'],r['regi_nev'])]=m.nkey(r['mai_nev_jelolt'])
def allowed(ker,tel): return m.ALLOW.get(ker) if ker else m.SUB.get(tel)
def ok_d(x,al): return al is None or x[2] is None or x[2] in al
def street_pts(k,al): return [x for x in sp.get(k,[]) if ok_d(x,al)]
allkeys=list(sp)
HN=collections.defaultdict(set)
TAKEN=collections.defaultdict(set)
def resolve(ker,tel,u):
    al=allowed(ker,tel); k0=m.nkey(u); yr,ip=igpts(u)
    cands=[]
    if street_pts(k0,al): cands.append((k0,'azonos_nev'))
    if (ker or tel,u) in KON: cands.append((KON[(ker or tel,u)],'konkordancia'))
    pool=[k for k in allkeys if k.split()[-1:]==k0.split()[-1:]]
    for b in difflib.get_close_matches(k0,pool,n=3,cutoff=0.82):
        if b!=k0: cands.append((b,'ocr_hasonlo'))
    if ip:  # nearest streets around Időgép point
        near=collections.Counter()
        for k in allkeys:
            pts=sp[k]
            for x in pts[:400]:
                if ok_d(x,al) and dist(ip[0],x)<120: near[k]+=1
        for k,_ in near.most_common(3): cands.append((k,'kozeli_utca'))
    best=None
    for k,how in cands:
        pts=street_pts(k,al)
        if not pts: continue
        dmin=min(dist(p,x) for p in ip for x in pts) if ip else None
        sc={'azonos_nev':0,'konkordancia':1,'ocr_hasonlo':2,'kozeli_utca':3}[how]
        if ip:
            lim=400 if how in('azonos_nev','konkordancia') else 250
            if how=='kozeli_utca': lim=80
            if dmin>lim: continue
        elif how in('kozeli_utca',): continue
        elif how=='ocr_hasonlo' and difflib.SequenceMatcher(None,k0,k).ratio()<0.88: continue
        hn={x[3] for x in pts}; mine=HN.get((ker,tel,u),set())
        cov=len(mine&hn)/len(mine) if mine else 0
        if how=='kozeli_utca' and (dmin is None or dmin>30 or cov<0.5 or k in TAKEN[ker or tel]): continue
        if how in('azonos_nev','konkordancia') and dmin is not None and dmin>120 and mine and cov<0.3: continue
        key=(sc, dmin if dmin is not None else 9e9)
        if best is None or key<best[0]: best=(key,k,how,dmin)
    return best,yr,ip
if __name__=='__main__':
    R=list(csv.DictReader(open(TAB,encoding='utf-8-sig'),delimiter=';'))
    for r in R:
        if r['type'] in('fo','al') and r['utca']:
            h=m.hsz(r['hazszam'])
            if h: HN[(r['kerulet'],r['telepules'] if not r['kerulet'] else '',r['utca'])].add(h)
    # 1. menet: azonos nevű / jelöltlistás feloldások -> ezek a mai utcák foglaltak a kerületben
    for key in list(HN.keys())+[(r['kerulet'],r['telepules'] if not r['kerulet'] else '',r['utca']) for r in R if r['type'] in('fo','al') and r['utca']]:
        pass
    keys={(r['kerulet'],r['telepules'] if not r['kerulet'] else '',r['utca']) for r in R if r['type'] in('fo','al') and r['utca']}
    first={k:resolve(*k) for k in keys}
    for (a,b,u),v in first.items():
        if v[0] and v[0][2] in('azonos_nev','konkordancia'): TAKEN[a or b].add(v[0][1])
    cache={}; stat=collections.Counter(); out=[]
    for r in R:
        g=dict(geo_lat='',geo_lon='',geo_pontossag='nincs',geo_mai_utca='',geo_modszer='',geo_idogep_ev='',geo_tav_idogep_m='')
        if r['type'] in('fo','al') and r['utca']:
            key=(r['kerulet'],r['telepules'] if not r['kerulet'] else '',r['utca'])
            if key not in cache: cache[key]=resolve(*key)
            best,yr,ip=cache[key]; al=allowed(r['kerulet'],r['telepules'])
            if ip: g['geo_idogep_ev']=str(yr)
            if best:
                _,k,how,dmin=best; g['geo_modszer']=how+('' if ip or how=='azonos_nev' else '_ellenorizetlen'); pts=street_pts(k,al)
                g['geo_mai_utca']=next((x[3] for x in m.streets.get(k,[]) if True),k)
                h=m.hsz(r['hazszam']); hit=[x for x in pts if x[3]==h] if h else []
                if hit:
                    if ip: hit.sort(key=lambda x:min(dist(p,x) for p in ip))
                    x=hit[0]; g.update(geo_lat=f'{x[0]:.6f}',geo_lon=f'{x[1]:.6f}',geo_pontossag='hazszam')
                elif h and any(x[3].isdigit() for x in pts):
                    hi=int(h); same=[x for x in pts if x[3].isdigit() and int(x[3])%2==hi%2] or [x for x in pts if x[3].isdigit()]
                    x=min(same,key=lambda x:abs(int(x[3])-hi))
                    g.update(geo_lat=f'{x[0]:.6f}',geo_lon=f'{x[1]:.6f}',geo_pontossag='hazszam_kozeli (%s)'%x[3])
                else:
                    if ip: x=ip[0]; g.update(geo_lat=f'{x[0]:.6f}',geo_lon=f'{x[1]:.6f}',geo_pontossag='utca_idogep')
                    else:
                        la=sum(x[0] for x in pts)/len(pts); lo=sum(x[1] for x in pts)/len(pts); g.update(geo_lat=f'{la:.6f}',geo_lon=f'{lo:.6f}',geo_pontossag='utca_kozep')
                if ip and g['geo_lat']: g['geo_tav_idogep_m']=str(round(min(dist(p,(float(g['geo_lat']),float(g['geo_lon']))) for p in ip)))
            elif ip:
                x=ip[0]; g.update(geo_lat=f'{x[0]:.6f}',geo_lon=f'{x[1]:.6f}',geo_pontossag='utca_idogep',geo_modszer='csak_idogep')
            stat[g['geo_pontossag'].split(' ')[0]]+=1
        r.update(g); out.append(r)
    w=csv.DictWriter(open(DST,'w',encoding='utf-8-sig',newline=''),fieldnames=list(out[0].keys()),delimiter=';'); w.writeheader(); w.writerows(out)
    n=sum(stat.values()); print(n,{k:(v,round(100*v/n,1)) for k,v in stat.most_common()})
    json.dump({f'{a}|{b}|{c}':[v[0][1] if v[0] else None,v[0][2] if v[0] else None,v[0][3] if v[0] else None,v[1]] for (a,b,c),v in cache.items()},open('/home/claude/work/geo/feloldas.json','w'),ensure_ascii=False)
