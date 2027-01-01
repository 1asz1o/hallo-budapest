import json,collections,statistics,re
pb=json.load(open('pb.json')); byid={r['id']:r for r in pb}
fp={p['mid']:p for p in json.load(open('fp_addr.json'))}
L=json.load(open('links_addr_clean.json'))
raw={}
for l in open('fortepan_hu.jsonl'):
    r=json.loads(l); raw[r['mid'][0]]=r
def bkey(l):
    p=fp[l['mid']]
    for a in p['addr']+p['addr_hist']:
        if a[2]==l['photo_address']: return (a[0],a[1][0] if a[1] else 0)
B=collections.defaultdict(lambda:{'photos':set(),'ents':set()})
for l in L:
    k=bkey(l); B[k]['photos'].add(l['mid']); B[k]['ents'].add(l['pb_id'])
donors=[];didx={}
def D(n):
    if n not in didx: didx[n]=len(donors); donors.append(n)
    return didx[n]
def clean(s): return re.sub(r'\s+',' ',s).strip(' ,;-–')[:80]
out=[]
for (sk,num),b in B.items():
    ents=[byid[i] for i in b['ents']]
    pts=[(e['lon'],e['lat']) for e in ents if e['lat']]
    if not pts: continue
    lon=statistics.median(p[0] for p in pts); lat=statistics.median(p[1] for p in pts)
    mai=collections.Counter(e['mai'] for e in ents if e['mai']).most_common(1)
    addr=(mai[0][0] if mai else sk)+' '+str(num)
    ph=[]
    for m in sorted(b['photos'],key=lambda m:((raw[m].get('year') or [0])[0],m)):
        r=raw[m]; ph.append([m,(r.get('year') or [None])[0],D((r.get('adomanyozo_name') or [''])[0])])
    ev=collections.defaultdict(list)
    for e in sorted(ents,key=lambda e:e['full']):
        ev[e['vol']].append(clean(e['full'] or e['nev']))
    out.append({'c':[round(lon,5),round(lat,5)],'a':addr,'f':ph,'e':{str(v):sorted(set(x))[:40] for v,x in sorted(ev.items())},'n':{str(v):len(set(x)) for v,x in ev.items()}})
json.dump({'forras':'Fortepan (fortepan.hu), CC BY-SA 3.0','adomanyozok':donors,'hazak':out},open('fortepan_web.json','w'),ensure_ascii=False,separators=(',',':'))
import os;print(len(out),'buildings',sum(len(o['f']) for o in out),'photo refs',os.path.getsize('fortepan_web.json')//1024,'KB')
print(sum(1 for o in out if any(y and y<1950 for _,y,_ in o['f'])),'buildings with a pre-1950 photo')
