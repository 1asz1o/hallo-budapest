import csv,json,re,collections,unicodedata,sys
sys.path.insert(0,'.')
from sector import sector
from link import A,fold,num
L=json.load(open('szak_link.json')); D=json.load(open('szak.json'))
byid={a['id']:a for a in A}
adr={}
for a in A:
    if a['geo_lat'] and a['utca'] and a['hazszam']:
        adr.setdefault((a['kerulet'],fold(a['utca'])[:10],num(a['hazszam'])[:3]),a)
span=collections.defaultdict(list)
for e in L: span[e['rovat']].append(e['page'])
cnt=collections.Counter(e['rovat'] for e in L)
gyan={r for r,n in cnt.items() if n>150 and max(span[r])-min(span[r])>2 and not re.match(r'(Ügyvédek|Orvosok)$',r)}
rows=[]
for k,e in enumerate(L):
    a=byid.get(e['kapcs_id']); src='kapcsolt_tetel'
    if not (a and a['geo_lat']):
        a=adr.get((e['kerulet'],fold(e['utca'])[:10],num(e['hazszam'])[:3])); src='azonos_cim' if a else ''
    rows.append(dict(sz_id=f'SZ{k+1:05d}',page=e['page'],col=e['col'],rovat=e['rovat'],fo_rovat=e['rovat'].split(' – ')[0],agazat=sector(e['rovat']),
        rovat_ellenorizendo='1' if e['rovat'] in gyan else '',nev=e['nev'],leiras=e['leiras'],kerulet=e['kerulet'],utca=e['utca'],hazszam=e['hazszam'],
        kozpont=e['kozpont'],szam=e['szam'],tovabbi_szam=e['tovabbi_szam'],conf=e['conf'],kapcs_id=e['kapcs_id'],kapcs_nev=e['kapcs_nev'],
        kapcs_modszer=e['kapcs_modszer'],kapcs_pont=e['kapcs_pont'],
        geo_lat=a['geo_lat'] if a else '',geo_lon=a['geo_lon'] if a else '',geo_pontossag=(a['geo_pontossag'] if a else ''),geo_forras=src if a else '',
        geo_kerulet=(a['kerulet'] if a else ''),raw=e['raw']))
OUT=sys.argv[1]
def w(fn,R,cols):
    with open(fn,'w',encoding='utf-8-sig',newline='') as f:
        x=csv.DictWriter(f,cols,delimiter=';'); x.writeheader(); x.writerows(R)
w(OUT+'/037_BPTEL_1929_szaknevsor_tetelek.csv',rows,list(rows[0]))
# rovatlista
lasd=D.get('lasd',{})
rv=[]
for r,n in sorted(cnt.items(),key=lambda x:min(span[x[0]])):
    rv.append(dict(rovat=r,fo_rovat=r.split(' – ')[0],agazat=sector(r),tetelszam=n,oldal_tol=min(span[r]),oldal_ig=max(span[r]),
        ellenorizendo='1' if r in gyan else '',kapcsolt_arany=round(sum(1 for e in L if e['rovat']==r and e['kapcs_modszer'])/n,2),lasd=' | '.join(lasd.get(r,[]))[:300]))
w(OUT+'/037_BPTEL_1929_szaknevsor_rovatok.csv',rv,list(rv[0]))
# betűrendes tábla bővítése
ag=collections.defaultdict(list)
for r in rows:
    if r['kapcs_id']: ag[r['kapcs_id']].append(r)
T=[]
for a in A:
    rs=ag.get(a['id'],[])
    b=dict(a); b['szak_rovatok']=' | '.join(sorted({r['rovat'] for r in rs})); b['szak_agazatok']=' | '.join(sorted({r['agazat'] for r in rs}))
    b['szak_fo_agazat']=collections.Counter(r['agazat'] for r in rs).most_common(1)[0][0] if rs else ''
    T.append(b)
w(OUT+'/037_BPTEL_1929-05_tetelek_v27_agazattal.csv',T,list(T[0]))
P=[dict(sz_id=r['sz_id'],agazat=r['agazat'],rovat=r['rovat'],nev=r['nev'],kerulet=r['geo_kerulet'] or r['kerulet'],utca=r['utca'],hazszam=r['hazszam'],
        geo_pontossag=r['geo_pontossag'],lat=r['geo_lat'],lon=r['geo_lon']) for r in rows if r['geo_lat']]
w(OUT+'/037_BPTEL_1929_szaknevsor_pontok_qgis.csv',P,list(P[0]))
print('tetel',len(rows),'kapcsolt',sum(1 for r in rows if r['kapcs_id']),'geo',len(P),collections.Counter(r['geo_forras'] for r in rows),'rovat',len(rv),'gyanus',len(gyan),'bovitett',sum(1 for t in T if t['szak_rovatok']))
