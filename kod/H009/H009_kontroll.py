# H009 – egyéves kontroll: a V001 eljárás 1947→1948, 1948→1949, 1949→1950;
# teljes minta és „tiszta személyi minta” (vezetéknév + gyakori utónév, a kulcs pontosan két szó)
import sys, json, collections, pickle
sys.argv=[sys.argv[0]]
import V001 as V
V.FAJL[1948]='04_adat_ocr/1948/077_tetelek_1948.csv'; V.FAJL[1947]='04_adat_ocr/1947/196_tetelek_1947.csv'
T={ev:V.betolt(ev) for ev in (1947,1948,1949)}
C={ev:V.betolt(ev,cel=True) for ev in (1948,1949,1950)}
# utónévlista: a három év főtételeinek második kulcsszava, ha legalább 150-szer fordul elő
cnt=collections.Counter()
for ev in T:
    for a in T[ev]:
        w=a['k'].split()
        if len(w)==2: cnt[w[1]]+=1
UTO={w for w,n in cnt.items() if n>=150}
print('utónév-szótár',len(UTO),sorted(UTO)[:60])
def szemely(a):
    w=a['k'].split(); return len(w)==2 and w[1] in UTO and w[0] not in UTO and len(w[0])>=3
ki={}
for a_,b_ in ((1947,1948),(1948,1949),(1949,1950)):
    A=T[a_]; B=C[b_]
    mod,par=V.parosit(A,B)
    n=sum(1 for x in A if x['k']); m=sum(x is not None for x in mod)
    S=[i for i,x in enumerate(A) if szemely(x)]
    ms=sum(mod[i] is not None for i in S)
    # hívószám-azonosság a személyi párokon
    pt=[i for i in S if mod[i] is not None and A[i]['tel'] and B[par[i]]['tel']]
    ua=sum(A[i]['tel']==B[par[i]]['tel'] for i in pt)
    # szám szerinti visszakeresés a személyi mintában: elveszett, de a szám a célévben azonos vezetéknévvel él
    tel=collections.defaultdict(list)
    for b in B:
        if b['tel']: tel[b['tel']].append(b['k'].split()[0] if b['k'] else '')
    vissza=sum(1 for i in S if mod[i] is None and A[i]['tel'] in tel and A[i]['k'].split()[0] in tel[A[i]['tel']])
    ki[f'{a_}-{b_}']=dict(fotetel=len(A),kulcsos=n,megmaradt=m,arany=round(m/n,3),
        szemely_n=len(S),szemely_megmaradt=ms,szemely_arany=round(ms/len(S),3),
        szemely_par_szammal=len(pt),szemely_azonos_szam=ua,azonos_szam_arany=round(ua/len(pt),3),
        szemely_szam_szerint_visszakeresve=vissza,szemely_arany_javitott=round((ms+vissza)/len(S),3),
        celev_keresett_sor=len(B))
    print(a_,b_,ki[f'{a_}-{b_}'],flush=True)
    pickle.dump((A,B,mod,par,S),open(f'out/k_{a_}_{b_}.pkl','wb'))
json.dump(ki,open('out/H009_kontroll.json','w'),ensure_ascii=False,indent=1)
