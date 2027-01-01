# H009 – szöveges visszakeresés a célév nyers OCR-szövegében.
# Ok: a gyenge OCR-ű részeken a sorbontás több bejegyzést egy „raw” sorba olvaszt; a benne lévő
# további nevek csak számmal, névtelen altételként („al”) kerülnek a táblába, így a névpárosító nem látja őket.
# Eljárás: a célév minden egyedi raw sora → ékezet nélküli szöveg; a meg nem talált kiinduló személyeket
# (tiszta személyi minta) „vezetéknév utónév” alakban keressük (pontos részsztring, majd a kezdőbetű-blokkban
# rapidfuzz partial_ratio ≥ 92 a teljes névre).
import sys, csv, json, pickle, re, collections
sys.argv=[sys.argv[0]]
import V001 as V
from rapidfuzz import fuzz
P='/mnt/user-data/uploads/AI_BP_TELEFON/04_adat_ocr/'
F={1948:'1948/077_tetelek_1948.csv',1949:'1949/077_tetelek_1949.csv',1950:'1950/077_tetelek_1950.csv'}
def szoveg(ev):
    seen=set(); out=[]
    for r in csv.DictReader(open(P+F[ev],encoding='utf-8-sig'),delimiter=';'):
        x=r['raw']
        if x in seen: continue
        seen.add(x); out.append(' '+re.sub(r'[^a-z0-9]+',' ',V.ascii_(x))+' ')
    return out
ki={}
for a_,b_ in ((1947,1948),(1948,1949),(1949,1950)):
    A,B,mod,par,S=pickle.load(open(f'out/k_{a_}_{b_}.pkl','rb'))
    T=szoveg(b_); egesz=''.join(T)
    blokk=collections.defaultdict(list)
    for t in T:
        for w in set(t.split()):
            if len(w)>=4: blokk[w[:3]].append(t)
    veszt=[i for i in S if mod[i] is None]
    pont=fz=0; minta=[]
    for i in veszt:
        vez,uto=A[i]['k'].split()
        if f' {vez} {uto}' in egesz: pont+=1; continue
        cel=f'{vez} {uto}'
        if any(fuzz.partial_ratio(cel,t)>=92 for t in blokk.get(vez[:3],[])[:400]):
            fz+=1
            if len(minta)<10: minta.append(A[i]['nev'])
    n=len(S); ms=n-len(veszt)
    ki[f'{a_}-{b_}']=dict(szemely_n=n,nevparositas=ms,arany_nevparositas=round(ms/n,3),
        szovegben_pontos=pont,szovegben_kozelito=fz,arany_szoveggel=round((ms+pont+fz)/n,3),
        nincs_nyoma=len(veszt)-pont-fz)
    print(a_,b_,ki[f'{a_}-{b_}'],minta[:6],flush=True)
json.dump(ki,open('out/H009_nyers_kereses.json','w'),ensure_ascii=False,indent=1)
