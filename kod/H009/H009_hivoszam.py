# H009 – hívószám szerinti visszakeresés: a név szerint meg nem talált 1949-es főtételek közül
# hánynak van meg a hívószáma 1950-ben, és ott milyen név áll
import pickle, csv, re, collections, json, sys
sys.argv=[sys.argv[0]]
import V001 as V
from rapidfuzz import fuzz
A,B,mod,par=pickle.load(open('out/par.pkl','rb'))
P='/mnt/user-data/uploads/AI_BP_TELEFON/04_adat_ocr/'
R50=list(csv.DictReader(open(P+'1950/077_tetelek_1950.csv',encoding='utf-8-sig'),delimiter=';'))
tel50=collections.defaultdict(list)
for r in R50:
    d=V.szam(r['szam'])
    if d: tel50[d].append(r)
def nevhas(a,r):
    kb=V.kulcs(r['nev'] or r['jelleg'] or r['raw'])
    if not kb or not a['k']: return 0
    s1=fuzz.ratio(a['k'],kb)
    va=a['k'].split()[0]; vb=kb.split()[0]
    return max(s1, 90 if (len(va)>=4 and fuzz.ratio(va,vb)>=85) else 0)
c=collections.Counter(); tip=collections.Counter(); ki=[]
# hány 1949-es szám létezik 1950-ben egyáltalán; a név szerint párosítottaknál azonos-e a szám
for i,a in enumerate(A):
    if not a['k']: continue
    if mod[i] is not None:
        b=B[par[i]]; c['par']+=1; c['par_szam_ua']+= (a['tel'] is not None and a['tel']==b['tel'])
        c['par_szam_b_van']+= b['tel'] is not None
        continue
    c['veszt']+=1
    if not a['tel'] or a['tel'] not in tel50: c['nincs_szam']+=1; continue
    best=max(tel50[a['tel']],key=lambda r:nevhas(a,r)); s=nevhas(a,best)
    if s>=85: c['szam_es_nev']+=1; tip[best['type']]+=1; ki.append((a['id'],best['id'],'szam_es_nev',a['nev'][:50],(best['nev'] or best['raw'])[:50]))
    else: c['szam_mas_nev']+=1; ki.append((a['id'],best['id'],'szam_mas_nev',a['nev'][:50],(best['nev'] or best['raw'])[:50]))
print(dict(c)); print('1950-es típus a szám+név találatoknál',dict(tip))
n=len(A)-sum(not x['k'] for x in A)
print('nyers',round(c['par']/n,3),'javított',round((c['par']+c['szam_es_nev'])/n,3))
with open('out/H009_hivoszam_visszakereses_BELSO.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['id_1949','id_1950','eset','nev_1949','nev_1950']); w.writerows(ki)
import random; random.seed(1)
for e in ('szam_es_nev','szam_mas_nev'):
    print('==',e); [print('  ',x[3],'|',x[4]) for x in random.sample([x for x in ki if x[2]==e],20)]
