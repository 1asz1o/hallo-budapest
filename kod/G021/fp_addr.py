import json,re,collections
from load_pb import street_key, house_nums
pb=json.load(open('pb.json'))
known=collections.Counter(r['sk_mai'] for r in pb if r['sk_mai'])
known_hist=collections.Counter(r['sk_hist'] for r in pb if r['sk_hist'])
KN=set(k for k,c in known.items() if c>=2)|set(k for k,c in known_hist.items() if c>=3)
maxw=max(len(k.split()) for k in KN)
TYPEW=r'(?:utca|út|útja|tér|tere|körút|rakpart|fasor|köz|sor|sétány)'
PAT=re.compile(r'((?:\S+\s+){0,6}?\S*'+TYPEW+r')\s+(\d+(?:\s*[-–/]\s*\d+)?(?:/?[a-zA-Z])?)\s*[\.,;)]')
def find_addrs(text):
    out=[]
    for m in PAT.finditer(text):
        phrase=street_key(m.group(1)); words=phrase.split()
        for n in range(min(len(words),maxw),0,-1):
            cand=' '.join(words[-n:])
            if cand in KN and len(cand)>5:
                out.append((cand,sorted(house_nums(m.group(2))),m.group(0).strip()));break
    return out
recs=[json.loads(l) for l in open('fortepan_hu.jsonl')]
res=[]
for r in recs:
    if not any('Budapest' in v for v in (r.get('varos_name') or [])): continue
    d=(r.get('description') or [''])[0]
    if not d: continue
    mod=re.sub(r'\([^)]*\)','',d)           # modern names
    hist=' '.join(re.findall(r'\(([^)]*)\)',d))  # parenthetical old names/numbers
    a=find_addrs(mod); h=find_addrs(hist+' .')
    if a or h: res.append(dict(mid=r['mid'][0],year=(r.get('year') or [None])[0],varos=r.get('varos_name'),desc=d,
        latlon=r.get('latlon'),addr=a,addr_hist=h,donor=(r.get('adomanyozo_name') or [''])[0],tags=r.get('cimke_name')))
json.dump(res,open('fp_addr.json','w'),ensure_ascii=False)
print(len(res),'Budapest photos with a parsed address')
import random;random.seed(3)
for x in random.sample(res,12): print(x['mid'],x['year'],x['addr'],x['addr_hist'],'|',x['desc'][:110])
