import csv,sys
def R(f): return [r for r in csv.DictReader(open(f),delimiter='\t',quoting=csv.QUOTE_NONE) if r['no'].isdigit()]
def S(rows,k): return sum(int(r[k]) for r in rows if r.get(k))
def rng(rows,a,b): return [r for r in rows if a<=int(r['no'])<=b]
def arit(rows):
    bad=[]
    for r in rows:
        a=int(r['athozat']) if r['athozat'] else 0; f=r['folyo']; m=r['merleg']
        if f and m and a+int(f)!=int(m): bad.append(r['no'])
    return bad
def pn(rows,k):
    v=[int(r[k]) for r in rows if r.get(k)]
    return sum(x for x in v if x>0), sum(x for x in v if x<0)
def divx(lf,rf):
    L={x['no']:x for x in R(lf)}; out=[]
    for x in R(rf):
        l=L.get(x['no'])
        if not l or not l.get('oszt_k'): 
            if x.get('osztalek') and l and not l.get('oszt_k'): out.append((x['no'],'bal üres',x['osztalek']))
            continue
        e=round(int(l['db'])*float(l['oszt_k'])); o=int(x['osztalek'] or 0)
        if e!=o: out.append((x['no'],e,o))
    return out
