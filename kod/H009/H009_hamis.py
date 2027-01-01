# H009 – a szöveges visszakeresés hamis találati aránya: véletlen vezetéknév + utónév párok,
# amelyek a kiinduló évben nem szerepelnek; ugyanaz a keresés, mint a H009_nyers.py-ban.
import sys, pickle, random, collections, json
sys.argv=[sys.argv[0]]
exec(open('H009_nyers.py').read().split('ki={}')[0])
random.seed(7); ki={}
for a_,b_ in ((1947,1948),(1948,1949),(1949,1950)):
    A,B,mod,par,S=pickle.load(open(f'out/k_{a_}_{b_}.pkl','rb'))
    van={A[i]['k'] for i in S}
    vez=[A[i]['k'].split()[0] for i in S]; uto=[A[i]['k'].split()[1] for i in S]
    T=szoveg(b_); egesz=''.join(T)
    blokk=collections.defaultdict(list)
    for t in T:
        for w in set(t.split()):
            if len(w)>=4: blokk[w[:3]].append(t)
    n=h=hp=0
    while n<1500:
        v=random.choice(vez); u=random.choice(uto)
        if f'{v} {u}' in van: continue
        n+=1
        if f' {v} {u}' in egesz: h+=1; hp+=1
        elif any(fuzz.partial_ratio(f'{v} {u}',t)>=92 for t in blokk.get(v[:3],[])[:400]): h+=1
    ki[f'{a_}-{b_}']=dict(n=n,talalat=h,pontos=hp,arany=round(h/n,3))
    print(a_,b_,ki[f'{a_}-{b_}'],flush=True)
json.dump(ki,open('out/H009_hamis_talalat.json','w'),indent=1)
