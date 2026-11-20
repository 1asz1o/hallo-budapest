import csv,collections,re,unicodedata,json,sys
OSM='/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/osm/budapest_cimpontok.tsv'
TAB='/mnt/user-data/outputs/AI_BP_TELEFON/04_adat_ocr/031_BPTEL_1929-05_tetelek_v26.csv'
ALLOW={'I':{1,11,12},'II':{2,1,12,3},'III':{3},'IV':{5},'V':{5,13},'VI':{6,13,14},'VII':{7,14},'VIII':{8,10},'IX':{9,10},'X':{10,14,8,17},'XI':{11,22,12},'XII':{12,2,11},'XIII':{13,4,6},'XIV':{14,10,16,7}}
SUB={'Ujpest':{4},'Újpest':{4},'Rákospalota':{15},'Pestujhely':{15},'Pestújhely':{15},'Kispest':{19},'Pesterzsébet':{20},'Erzsébetfalva':{20},'Csepel':{21},'Budafok':{22},'Albertfalva':{11},'Nagytétény':{22},'Mátyásföld':{16},'Sashalom':{16},'Cinkota':{16},'Rákosszentmihály':{16},'Pestszentlőrinc':{18},'Békásmegyer':{3},'Csillaghegy':{3},'Pesthidegkut':{2},'Rákoskeresztur':{17},'Rákoshegy':{17},'Rákosliget':{17},'Pestszenterzsébet':{20},'Soroksár':{23},'Rákosfalva':{14}}
def strip(s):
    s=unicodedata.normalize('NFKD',s.lower()); s=''.join(c for c in s if not unicodedata.combining(c)); return re.sub(r'[^a-z0-9 ]','',s)
SUF=[(r'[- ]u\.?$',' utca'),(r'[- ]utca$',' utca'),(r'[- ]út$',' ut'),(r'[- ]ut$',' ut'),(r'[- ]krt\.?$',' korut'),(r'[- ]körút$',' korut'),(r'[- ]tér$',' ter'),(r'[- ]rkp\.?$',' rakpart'),(r'[- ]rakpart$',' rakpart'),(r'[- ]köz$',' koz'),(r'[- ]sor$',' sor'),(r'[- ]fasor$',' fasor'),(r'[- ]lépcső$',' lepcso'),(r'[- ]sétány$',' setany'),(r'[- ]tere$',' tere')]
def nkey(u):
    u=u.strip()
    for a,b in SUF: 
        if re.search(a,u): u=re.sub(a,' '+b.strip(),u); break
    k=strip(u.replace('-',' '))
    k=re.sub(r'\s+',' ',k).strip()
    k=k.replace('cz','c').replace('y ',' i ') if False else k
    return k
def hsz(h):
    m=re.match(r'\d+',h or ''); return m.group() if m else ''
# OSM index
idx=collections.defaultdict(list); streets=collections.defaultdict(list)
for r in csv.DictReader(open(OSM,encoding='utf-8'),delimiter='\t'):
    st=r['addr:street']; pc=r['addr:postcode']; 
    if not st or not r['@lat']: continue
    try: d=int(pc[1:3]) if pc and pc.startswith('1') and len(pc)==4 else None
    except: d=None
    k=nkey(st); h=hsz(r['addr:housenumber'])
    rec=(float(r['@lat']),float(r['@lon']),d,st,r['addr:housenumber'])
    if h: idx[(k,h)].append(rec)
    streets[k].append(rec)
if __name__=='__main__':
    R=list(csv.DictReader(open(TAB,encoding='utf-8-sig'),delimiter=';'))
    E=[r for r in R if r['type'] in('fo','al') and r['utca']]
    c=collections.Counter(); miss=collections.Counter()
    for r in E:
        allow=ALLOW.get(r['kerulet']) if r['kerulet'] else SUB.get(r['telepules'])
        k=nkey(r['utca']); h=hsz(r['hazszam'])
        cand=[x for x in idx.get((k,h),[]) if allow is None or x[2] in allow or x[2] is None]
        if cand: c['hazszam']+=1; continue
        sc=[x for x in streets.get(k,[]) if allow is None or x[2] in allow or x[2] is None]
        if sc: c['csak_utca']+=1
        else: c['nincs']+=1; miss[(r['kerulet'] or r['telepules'],r['utca'])]+=1
    n=len(E); print(n,{k:(v,round(100*v/n,1)) for k,v in c.items()})
    print(miss.most_common(40))
    json.dump([[k[0],k[1],v] for k,v in miss.most_common()],open('/tmp/miss.json','w'),ensure_ascii=False)
