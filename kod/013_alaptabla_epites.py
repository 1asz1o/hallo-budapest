# alaptábla felépítése két menetben: 1) rows -> STEMMAP, 2) rows újra, 3) post
import sys,csv,collections,importlib
mod=importlib.import_module(sys.argv[1]); F='/home/claude/work/full/1929b'; dst=sys.argv[2]
R=mod.rows(F); c=collections.Counter(r['utca'] for r in R if r.get('utca') and '-' in r['utca'])
best={}
for u,n in c.most_common():
    st=mod.fold(u.rsplit('-',1)[0])
    if n>=8 and st not in best: best[st]=u
mod.STEMMAP=best; R=mod.rows(F); mod.post(R)
w=csv.DictWriter(open(dst,'w',newline='',encoding='utf-8-sig'),mod.COLS,delimiter=';',extrasaction='ignore',restval=''); w.writeheader(); w.writerows(R)
E=[r for r in R if r['type'] in('fo','al')]; n=len(E)
print(len(R),'tetel',n,'fo',sum(r['type']=='fo' for r in E),'ker',round(100*sum(bool(r['kerulet']) for r in E)/n,1),'utca',round(100*sum(bool(r['utca']) for r in E)/n,1),'teljes',sum(bool(r['kerulet'] and r['utca'] and r['hazszam']) for r in E),dict(collections.Counter(r['type'] for r in R)),'megj',dict(collections.Counter(r.get('megj','') for r in R)))
