# H010 – hatás: a H009 egyéves kontrollja (V001-eljárás, tiszta személyi minta) az újrabontott táblákon
import sys, json, collections
sys.argv=[sys.argv[0]]
import V001 as V
U='/mnt/user-data/uploads/AI_BP_TELEFON/'; O='/home/claude/h010/out/'
V.P=''
V.FAJL.update({1947:U+'04_adat_ocr/1947/196_tetelek_1947.csv',1948:O+'077_tetelek_1948.csv',1949:O+'077_tetelek_1949.csv',1950:O+'077_tetelek_1950.csv'})
T={ev:V.betolt(ev) for ev in (1947,1948,1949)}
C={ev:V.betolt(ev,cel=True) for ev in (1948,1949,1950)}
cnt=collections.Counter()
for ev in T:
    for a in T[ev]:
        w=a['k'].split()
        if len(w)==2: cnt[w[1]]+=1
UTO={w for w,n in cnt.items() if n>=150}
def szemely(a):
    w=a['k'].split(); return len(w)==2 and w[1] in UTO and w[0] not in UTO and len(w[0])>=3
H9=json.load(open('/home/claude/h009/out/H009_stat.json'))
ki={}
for a_,b_ in ((1947,1948),(1948,1949),(1949,1950)):
    A=T[a_]; B=C[b_]; mod,par=V.parosit(A,B)
    n=sum(1 for x in A if x['k']); m=sum(x is not None for x in mod)
    S=[i for i,x in enumerate(A) if szemely(x)]; ms=sum(mod[i] is not None for i in S)
    nc,hc=V.kontroll_cim(A,B,mod)
    p=f'{a_}-{b_}'
    ki[p]=dict(teljes_minta=round(m/n,3),teljes_minta_H009=H9[p]['teljes_minta_V001'],
               szemely_n=len(S),szemely_arany=round(ms/len(S),3),szemely_arany_H009=H9[p]['nevparositas'],
               becsult_valodi_H009=H9[p]['becsult_valodi'],cimkontroll=round(hc/nc,3))
    print(p,ki[p],flush=True)
json.dump(ki,open(O+'H010_hatas.json','w'),ensure_ascii=False,indent=1)
