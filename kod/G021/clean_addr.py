import json,collections,math,statistics
pb=json.load(open('pb.json')); fp={p['mid']:p for p in json.load(open('fp_addr.json'))}
L=json.load(open('links_addr.json'))
pts=collections.defaultdict(list)
for r in pb:
    if r['sk_mai'] and r['lat']: pts[r['sk_mai']].append((r['lat'],r['lon']))
spread={}
for k,v in pts.items():
    la=statistics.median(x[0] for x in v); lo=statistics.median(x[1] for x in v)
    ds=sorted(math.hypot((a-la)*111.2,(b-lo)*75.1) for a,b in v); spread[k]=ds[int(len(ds)*0.9)]
OLD={'Budapest '+x+'.' for x in 'I II III IV V VI VII VIII IX X XI XII XIII XIV'.split()}
keep=[];drop=collections.Counter()
for l in L:
    if l['check']=='spatial': keep.append(l); continue
    p=fp[l['mid']]; key=[a for a in (p['addr']+p['addr_hist']) if a[2]==l['photo_address']][0][0]
    if not any(v in OLD for v in (p['varos'] or [])): drop['outer district']+=1; continue
    if spread.get(key,9)>1.5: drop['street name in several places']+=1; continue
    l['check']='street name, compact street'; keep.append(l)
json.dump(keep,open('links_addr_clean.json','w'),ensure_ascii=False)
print(len(keep),dict(drop),len({l['mid'] for l in keep}),'photos', dict(collections.Counter(l['check'] for l in keep)))
