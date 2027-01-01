# H009 – az 1949-ben meglévő, 1950-ben meg nem talált főtételek bontása
import pickle, csv, re, collections, json, sys
sys.argv=[sys.argv[0]]
import V001 as V
from rapidfuzz import fuzz
A,B,mod,par=pickle.load(open('out/par.pkl','rb'))
P='/mnt/user-data/uploads/AI_BP_TELEFON/04_adat_ocr/'
R50=list(csv.DictReader(open(P+'1950/077_tetelek_1950.csv',encoding='utf-8-sig'),delimiter=';'))
R49={r['id']:r for r in csv.DictReader(open(P+'1949/077_tetelek_1949.csv',encoding='utf-8-sig'),delimiter=';')}
SZERV=re.compile(r'\b(rt|r\.t|kft|bt|vall|vállalat|gyár|gyar|iroda|szövetkezet|szov|egyesület|egyesulet|intézet|intezet|hivatal|minisztérium|bank|társaság|tarsasag|üzem|uzem|n\.v|nemzeti|állami|allami|kórház|korhaz|iskola|egylet|szakszervezet|párt|part|kereskedés|kereskedes|ipar|telep|műhely|muhely|bizottság|tanács|pénztár|kft\.|r\.-t)\b',re.I)
def tipus(a):
    r=R49[a['id']]; s=(r['nev']+' '+r['jelleg'])
    if r['lakas']=='1': return 'lakás'
    return 'szervezet' if SZERV.search(s) else 'személy'
# 1950: minden sor hívószámmal (al-tételek is), és név szerint az al-tételek is
tel50=collections.defaultdict(list); key50al=collections.defaultdict(list)
for r in R50:
    d=V.szam(r['szam'])
    if d: tel50[d].append(r)
    if r['type']=='al':
        k=V.kulcs(r['nev'] or r['jelleg']); 
        if k: key50al[k].append(r)
st=collections.defaultdict(collections.Counter); minta=collections.defaultdict(list)
for i,a in enumerate(A):
    if not a['k']: continue
    t=tipus(a); st['tipus'][(t,mod[i] is not None)]+=1
    if mod[i] is not None: continue
    if a['tel'] and a['tel'] in tel50:
        nevek=[x['nev'] or x['jelleg'] for x in tel50[a['tel']]]
        hasonlo=any(fuzz.partial_ratio(V.ascii_(a['nev'])[:20],V.ascii_(n))>=80 for n in nevek)
        kat='szám megvan, hasonló név' if hasonlo else 'szám megvan, más név'
    elif a['k'] in key50al: kat='név csak altételként'
    else: kat='nincs nyoma'
    st['veszt'][(t,kat)]+=1
    if len(minta[(t,kat)])<15: minta[(t,kat)].append((a['nev'][:45], a['tel'], [ (x['nev'] or x['jelleg'])[:45] for x in tel50.get(a['tel'],[])][:2]))
for k,v in st.items():
    print(k); [print('  ',kk,vv) for kk,vv in sorted(v.items())]
for k,v in minta.items():
    print('==',k); [print('   ',x) for x in v[:8]]
pickle.dump(minta,open('out/minta.pkl','wb'))
