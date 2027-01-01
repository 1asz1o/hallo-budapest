import json,collections,math,csv
pb=json.load(open('pb.json')); fp=json.load(open('fp_addr.json'))
idx_m=collections.defaultdict(list); idx_h=collections.defaultdict(list)
for i,r in enumerate(pb):
    for n in r['nums']:
        if r['sk_mai']: idx_m[(r['sk_mai'],n)].append(i)
        if r['sk_hist']: idx_h[(r['sk_hist'],n)].append(i)
def dist(a,b,c,d): return math.hypot((a-c)*111.2,(b-d)*111.2*math.cos(math.radians(47.5)))
links=[];photos_hit=set()
for p in fp:
    ll=None
    for s in p.get('latlon') or []:
        try: la,lo=map(float,s.split(',')); ll=(la,lo); break
        except: pass
    for kind,addrs,idx in (('mai',p['addr'],idx_m),('hist',p['addr_hist'],idx_h)):
        for key,nums,raw in addrs:
            seen=set()
            for n in nums:
                for i in idx.get((key,n),[]):
                    if i in seen: continue
                    seen.add(i); r=pb[i]
                    d=dist(ll[0],ll[1],r['lat'],r['lon']) if (ll and r['lat']) else None
                    if d is not None and d>1.5: continue
                    links.append(dict(mid=p['mid'],photo_year=p['year'],photo_address=raw,addr_kind=kind,
                        vol=r['vol'],pb_id=r['id'],name=r['nev'],entry=r['full'][:200],pb_street=r['utca'],pb_hsz=r['hsz'],
                        dist_km=round(d,2) if d is not None else '',check='spatial' if d is not None else 'street name only'))
                    photos_hit.add(p['mid'])
json.dump(links,open('links_addr.json','w'),ensure_ascii=False)
print(len(links),'links;',len(photos_hit),'photos linked to >=1 subscriber')
print(collections.Counter(l['vol'] for l in links))
print(collections.Counter(l['check'] for l in links))
pc=collections.Counter(l['mid'] for l in links); print('median subscribers per photo',sorted(pc.values())[len(pc)//2])
