# N031l – a jelölt név megerősítése a lapkép újraolvasásával; kezdőbetű pótlása a lapképről
import pandas as pd, re, os, glob, unicodedata
from difflib import SequenceMatcher
exec(open('N031i_lapsor.py').read())
fold=lambda s: unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode()
NC={1929:4,1936:3,1945:4,1946:4,1947:4,1948:4,1949:4,1950:4}
def elso_szavak(s,n=2):
    return [w for w in re.findall(r'[A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű]{3,}',s or '')][:n]
def megerosit(jelolt,lapszoveg):
    if not jelolt or not lapszoveg: return None,jelolt
    L=[fold(w) for w in re.findall(r'[^\W\d_]{2,}',lapszoveg)]
    sz=elso_szavak(jelolt,2)
    if not sz: return None,jelolt
    ok=[]
    uj=jelolt
    for k,w in enumerate(sz):
        fw=fold(w); best=0
        for x in L:
            r=SequenceMatcher(None,fw,x).ratio()
            if k==0 and w[0].islower() and x.endswith(fw[-max(3,len(fw)-1):]) and 1<=len(x)-len(fw)<=2:
                # lemaradt kezdőbetű a lapképről
                m=re.search(r'([^\W\d_]{1,2})'+re.escape(w[:3]),lapszoveg) 
                r=max(r,0.9)
            best=max(best,r)
        ok.append(best>=0.8)
    return ok[0] and (len(ok)==1 or ok[1] or len(sz[0])>=6),uj
def kezdobetu_lap(jelolt,lapszoveg):
    if not jelolt or not lapszoveg or not jelolt[0].islower(): return jelolt,''
    w=elso_szavak(jelolt,1)
    if not w: return jelolt,''
    w=w[0]
    for m in re.finditer(r'([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüűäëï]{0,1})('+re.escape(w[:3])+')',lapszoveg):
        pre=m.group(1)
        if 1<=len(pre)<=2: return pre.replace('ä','á').replace('ö','ő' if False else 'ö')+jelolt,'kezdőbetű a lapképről ('+pre+')'
    return jelolt,''

# ---- 2. változat: szavankénti megerősítés és a csonka első szó javítása a lapkép olvasatából
STOPM={'dr','ifj','ozv','es','a','az','tul','ny','kir','okl','lakasa','u','ut','ter','krt'}
def jelentos(s):
    return [w for w in re.findall(r'[^\W\d_]{3,}',s or '') if fold(w) not in STOPM][:5]
def lapszavak(t): return [w for w in re.findall(r'[^\W\d_]{3,}',t or '')]
def hasonlo(a,b): return SequenceMatcher(None,fold(a),fold(b)).ratio()
def javit_es_megerosit(c,txt):
    """visszaad: (javított név, egyező szavak száma, megjegyzés)"""
    if not c or not txt: return c,0,''
    L=lapszavak(txt); W=jelentos(c); megj=''
    if not W: return c,0,''
    # csonka/szemetes első szó: ha a második szó a lapon kezdőbetűvel bővebben áll, az első szót elhagyjuk és a kezdőbetűt pótoljuk
    for i in (0,1):
        if i>=len(W): break
        tok=W[i]; ft=fold(tok)
        if len(ft)<3 or any(fold(x)==ft for x in L): continue
        if not (tok[0].islower() or i==1): continue
        uj=None
        for x in L:
            fx=fold(x)
            if fx.endswith(ft) and 1<=len(fx)-len(ft)<=2 and x[0].isupper(): uj=x[:len(x)-len(tok)]+tok; break
            if len(fx)==len(ft)>=5 and fx[1:]==ft[1:] and fx[0]!=ft[0] and x[0].isupper(): uj=x[0]+tok[1:]; break
        if uj:
            pos=c.find(tok); c=uj+c[pos+len(tok):]
            megj=f'első szó a lapképről javítva ({tok} → {uj})'; W=jelentos(c); break
    jo=[any(hasonlo(w,x)>=0.78 for x in L) for w in W]
    n=sum(jo); elso=bool(jo and jo[0])
    ok=elso and (n>=2 or (len(W)==1 and len(W[0])>=6))
    return c,n if ok else -n,megj
