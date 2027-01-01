import json, os, sys
F={}
for fn in ['n028v3.jsonl','n028v4.jsonl']:
    for l in open(fn):
        x=json.loads(l)
        if x['talalt']: F[x['id']]=x
S=json.load(open('app/sorok.json'))
for r in S:
    if r['id'] in F and os.path.exists(f"oldal4/{r['id']}.jpg"):
        r['yfr']=F[r['id']]['yfr']; r['xfr']=F[r['id']]['xfr']; r['tt']=1
json.dump(S,open('app/sorok.json','w'),ensure_ascii=False,separators=(',',':'))
kesz=set(json.load(open('/tmp/feltoltve.json'))) if os.path.exists('/tmp/feltoltve.json') else set()
uj=[i for i in sorted(F) if i not in kesz and os.path.exists(f'oldal4/{i}.jpg')]
lim=int(sys.argv[1]) if len(sys.argv)>1 else 120
uj=uj[:lim]
print(len(F), len(uj), round(sum(os.path.getsize(f'oldal4/{i}.jpg') for i in uj)/1e6,1),'MB')
json.dump([{"as":f"oldal2/{i}.jpg","path":f"/home/claude/N023/oldal4/{i}.jpg"} for i in uj],open('/tmp/upl.json','w'))
json.dump(sorted(kesz|set(uj)),open('/tmp/feltoltve_uj.json','w'))
