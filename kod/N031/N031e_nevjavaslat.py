# N031e – a jelölt név megtisztítása, kezdőbetű pótlása, betűrendi és évközi ellenőrzés
import pandas as pd, re, unicodedata, json
from difflib import SequenceMatcher
fold=lambda s: unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode().replace('cz','c')
E=pd.read_pickle('pontok/nevtelen_jeloltek.pkl')
ROM=r'(?:[IVXL1l]{1,5}|IV|VI{0,3}|IX|XI{0,3}|XIV)'
CIMKEZDET=re.compile(r'^\s*(?:[IVXL1]{1,5}\.?\s+[A-ZÁÉÍÓÖŐÚÜŰ][\wáéíóöőúüű]*[- ](?:u|út|utca|tér|krt|körút|sor|rakpart)\b|lakása|lakás|telep|fiók|üzlet|iroda|raktár)',re.I)
TEL=re.compile(r'\d{1,3}\s?-\s?\d{2,3}')
def nevszeru(s):
    if not s or len(s)<3: return False
    if not re.match(r'[A-ZÁÉÍÓÖŐÚÜŰ]',s): return False
    w=re.match(r'[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüűA-ZÁÉÍÓÖŐÚÜŰ\-]+',s)
    if not w or len(w.group())<3: return False
    if re.match(r'^[IVXL]{1,5}\b',s): return False      # kerületszám
    if CIMKEZDET.match(s) or TEL.search(s): return False
    return True
def tisztit(s):
    if not isinstance(s,str): return None
    s=re.sub(r'\s+',' ',s).strip()
    s=re.sub(r'^(?:[\]\[\|!/\\"\'`´,.;:()\-—_~°*+]|\b[ivlI1]\b(?=[\[\]\|/ ]))+\s*','',s)   # bevezető szemét
    s=re.sub(r'^[\[\]|]+','',s).strip()
    # záró kerületjel / írásjel
    for _ in range(3):
        s=re.sub(r'[,;]?\s*(?:[IVXL1]{1,5}|[IVX]{1,4}\s?[.!])\s*[.!,;:|]*\s*$','',s).strip()
        s=re.sub(r'[\s,;:!|/\-—_]+$','',s).strip()
    return s
def kezdobetu(s,P,N):
    """ha a név kisbetűvel kezdődik (lemaradt a kezdőbetű), a betűrendi szomszédból pótoljuk"""
    if not s or not re.match(r'[a-záéíóöőúüű]',s): return s,''
    for ref in [P,N]:
        if not isinstance(ref,str) or not ref: continue
        for k in (1,2):
            if fold(ref[k:]).startswith(fold(s)[:2]):
                return ref[:k]+s,'kezdőbetű pótolva ('+ref[:k]+')'
    return s,''
def kulcs(s):
    m=re.match(r'[A-ZÁÉÍÓÖŐÚÜŰa-záéíóöőúüű][\wáéíóöőúüű\-]*',s or '')
    return fold(m.group()) if m else ''
def betusorrend(c,P,N):
    k=kulcs(c)[:3]
    if not k or not isinstance(P,str) or not isinstance(N,str): return None
    p,n=kulcs(P)[:3],kulcs(N)[:3]
    if not p or not n: return None
    return p[:2]<=k[:2]<=n[:2] or p[:1]<=k[:1]<=n[:1] and len(set([p[0],n[0]]))==2
E['P']=E.P.apply(lambda L: next((x for x in L if nevszeru(x)),None)); E['N']=E.N.apply(lambda L: next((x for x in L if nevszeru(x)),None))
rows=[]
for _,r in E.iterrows():
    c=tisztit(r.farok) if r.kat in ('al_0','fo_0') else None
    c,megj=kezdobetu(c,r.P,r.N)
    ok=nevszeru(c)
    rows.append(dict(jelolt=c,kezdobetu=megj,nevszeru=ok,betusorrend=betusorrend(c,r.P,r.N) if ok else None))
E=pd.concat([E,pd.DataFrame(rows,index=E.index)],axis=1)
E.to_pickle('pontok/nevtelen_jeloltek2.pkl')
a=E[E.kat.isin(['al_0','fo_0'])]
print(a.groupby('ev').apply(lambda g: pd.Series({'n':len(g),'nevszeru':g.nevszeru.sum(),'betu_ok':(g.betusorrend==True).sum(),'betu_rossz':(g.betusorrend==False).sum(),'kezdobetu':(g.kezdobetu!='').sum()})))
