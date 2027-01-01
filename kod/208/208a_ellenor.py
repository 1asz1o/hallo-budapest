# 208a ellenőrzés: a böngészőbeli párszámítás (Python-másolat) egyezik-e a 194c évpár-fájljaival
import json
S='/home/claude/work/site/data/racs/'
def par(P,a,b):
    V=P['varos']; out=[]
    for f in P['features']:
        p=f['properties']; t=p.get('t',{}); q={}
        for kor in 'js':
            na=p.get(kor,{}).get(str(a),0); nb=p.get(kor,{}).get(str(b),0); ta=t.get(str(a),0); tb=t.get(str(b),0)
            va=V.get(f'{a}{kor}'); vb=V.get(f'{b}{kor}')
            if ta>=10 and tb>=10 and va and vb and (na or nb): q[kor+'dlq']=round(nb/tb/vb-na/ta/va,2)
            g=p.get('g',{}).get(f'{a}_{b}')
            if g and g['js'.index(kor)]>=0: q[kor+'mg']=round(100*g['js'.index(kor)]/na,1); q[kor+'mgn']=na
            q[kor+'na']=na; q[kor+'nb']=nb
        if any(k in q for k in ('jdlq','sdlq','jmg','smg')): out.append((json.dumps(f['geometry']['coordinates'][0][0]),q))
    return dict(out)
for m in (200,500):
    P=json.load(open(S+f'cegp_{m}.json'))
    for a,b in [(1906,1917),(1929,1936),(1936,1948),(1949,1950)]:
        new=par(P,a,b); old={json.dumps(f['geometry']['coordinates'][0][0]):{k:v for k,v in f['properties'].items() if k not in('id','m')} for f in json.load(open(S+f'cegv{a}_{b}_{m}.json'))['features']}
        diff=[k for k in set(new)|set(old) if new.get(k)!=old.get(k)]
        print(m,a,b,len(new),len(old),'eltérés',len(diff), (new.get(diff[0]),old.get(diff[0])) if diff else '')
