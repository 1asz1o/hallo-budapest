# N031i – a lapképről olvasott szövegben megkeresi a hívószámot, és összeszedi a fölötte álló, ugyanahhoz a tételhez tartozó sorokat
import pandas as pd, re, os, unicodedata
fold=lambda s: unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode()
TELRE=re.compile(r'\d{1,3}[-—–]\d{2,3}(?:[-—–]\d{2})?\W*$')
_cache={}
def lap(kotet,resz,p):
    f=f'ocr/{kotet}_{resz or "f"}_{p:04d}.tsv'
    if f in _cache: return _cache[f]
    if not os.path.exists(f): return None
    t=pd.read_csv(f,sep='\t',quoting=3,dtype={'text':str},keep_default_na=False)
    t=t[(t.level==5)&(t.text.str.strip()!='')].copy()
    t['d']=t.text.str.replace(r'\D','',regex=True)
    t['cx']=t.left+t.width/2; t['bottom']=t.top+t.height
    _cache[f]=t; return t
def sorok(w):
    """szavak → sorok (függőleges átfedés alapján)"""
    w=w.sort_values(['top','left']); L=[]
    for _,r in w.iterrows():
        cy=r.top+r.height/2
        for s in L:
            if abs(s['cy']-cy)<max(10,r.height*0.6): s['w'].append(r); s['cy']=(s['cy']+cy)/2; break
        else: L.append(dict(cy=cy,w=[r]))
    L.sort(key=lambda s:s['cy'])
    return [(s['cy'],' '.join(x.text for x in sorted(s['w'],key=lambda x:x.left))) for s in L]
def keres(kotet,resz,p,col,ncol,szam,y_nyers=None):
    t=lap(kotet,resz,p)
    if t is None: return None,'nincs lapkép'
    d=re.sub(r'\D','',szam if isinstance(szam,str) else '')
    if len(d)<4: return None,'nincs szám'
    c=t[t.d==d]
    if c.empty: c=t[t.d.str.endswith(d[-5:])&(t.d.str.len()>=len(d)-1)&(t.d.str.len()<=len(d)+1)]
    if c.empty: return None,'szám nem található a lapon'
    W=t.right.max() if 'right' in t else (t.left+t.width).max()
    colw=W/ncol
    # a hasáb szerinti jelölt
    c=c.assign(hasab=(c.left+c.width)//colw+1)
    if len(c)>1:
        cc=c[c.hasab==col]
        if len(cc)>=1: c=cc
        if len(c)>1 and y_nyers is not None: c=c.iloc[(c.top-y_nyers).abs().argsort()[:1]]
    ph=c.iloc[0]
    jobb=ph.left+ph.width; bal=jobb-colw*0.98
    lh=max(20,ph.height*1.6)
    w=t[(t.cx>bal)&(t.cx<jobb+15)&(t.top>ph.top-lh*5)&(t.top<ph.top+lh*0.6)]
    S=sorok(w)
    # a hívószám sora: a szám előtti rész
    i=min(range(len(S)),key=lambda k:abs(S[k][0]-(ph.top+ph.height/2)))
    sor=S[i][1]; k=sor.find(ph.text)
    reszek=[sor[:k] if k>=0 else sor]
    for j in range(i-1,-1,-1):
        s=S[j][1].strip()
        if TELRE.search(s) or re.search(r'\d{3}[-—–]\d{3}\s*$',s): break   # előző tétel vége
        reszek.insert(0,s)
        if len(reszek)>4: break
    return ' '.join(reszek).strip(),'ok'

# ---- 2. változat: a tétel első sora a függő behúzás alapján (az új tétel sora a hasáb bal szélén kezdődik, a folytatósorok beljebb)
import numpy as np
def tetel_eleje(kotet,resz,p,col,ncol,szam,y_nyers=None):
    t=lap(kotet,resz,p)
    if t is None: return None,'nincs lapkép'
    d=re.sub(r'\D','',szam if isinstance(szam,str) else '')
    if len(d)<4: return None,'nincs szám'
    c=t[t.d==d]
    if c.empty: c=t[t.d.str.endswith(d[-5:])&(t.d.str.len()>=len(d)-1)&(t.d.str.len()<=len(d)+1)]
    if c.empty: return None,'szám nem található a lapon'
    W=(t.left+t.width).max(); colw=W/ncol
    c=c.assign(hasab=(c.left+c.width)//colw+1)
    if len(c)>1 and (c.hasab==col).any(): c=c[c.hasab==col]
    if len(c)>1 and y_nyers is not None: c=c.iloc[(c.top-y_nyers).abs().argsort()[:1]]
    ph=c.iloc[0]; jobb=ph.left+ph.width
    w=t[(t.left>=jobb-colw*1.02)&(t.left+t.width<=jobb+25)]
    S=[]   # sorok: (cy, bal, szöveg)
    for cy,txt in sorok(w[(w.top>ph.top-ph.height*40)&(w.top<ph.top+ph.height*40)]):
        S.append(cy)
    # sorok újra, a bal kezdőponttal
    ww=w[(w.top>ph.top-ph.height*40)&(w.top<ph.top+ph.height*40)].sort_values(['top','left'])
    L=[]
    for _,r in ww.iterrows():
        cy=r.top+r.height/2
        for s in L:
            if abs(s['cy']-cy)<max(10,r.height*0.6): s['w'].append(r); break
        else: L.append(dict(cy=cy,w=[r]))
    L.sort(key=lambda s:s['cy'])
    if not L: return None,'nincs sor'
    starts=np.array([min(x.left for x in s['w']) for s in L])
    Lm=np.percentile(starts,15); beh=max(12,ph.height*0.8)
    i=min(range(len(L)),key=lambda k:abs(L[k]['cy']-(ph.top+ph.height/2)))
    j=i
    while j>=0 and starts[j]>Lm+beh: j-=1
    if j<0 or i-j>5: return None,'tételkezdet nem azonosítható'
    sz=lambda s:' '.join(x.text for x in sorted(s['w'],key=lambda x:x.left))
    return dict(elso_sor=sz(L[j]),szoveg=' '.join(sz(L[k]) for k in range(j,i+1)),sorok=i-j+1),'ok'

# ---- 3. változat: hasábhatárok a szódobozok vízszintes lefedettségéből (hasábköz = szó nélküli sáv)
_hcache={}
def hasabok(t,key):
    """hasábközök: a simított szólefedettség mély minimumai (≥ 300 px távolságra egymástól)"""
    if key in _hcache: return _hcache[key]
    W=int((t.left+t.width).max())+2; cov=np.zeros(W)
    for l,w in zip(t.left.values,t.width.values): cov[int(l):int(l+w)]+=1
    cs=np.convolve(cov,np.ones(31)/31,mode='same')
    belso=cs[cs>cs.max()*0.15]; med=np.median(belso) if len(belso) else 1
    jel=[x for x in range(40,W-40) if cs[x]<0.55*med and cs[x]==cs[max(0,x-150):x+150].min()]
    g=[]
    for x in jel:
        if not g or x-g[-1]>=300: g.append(x)
        elif cs[x]<cs[g[-1]]: g[-1]=x
    _hcache[key]=[(x-1,x+1) for x in g]; return _hcache[key]
def tetel_eleje3(kotet,resz,p,col,ncol,szam,y_nyers=None):
    t=lap(kotet,resz,p)
    if t is None: return None,'nincs lapkép'
    d=re.sub(r'\D','',szam if isinstance(szam,str) else '')
    if len(d)<4: return None,'nincs szám'
    c=t[t.d==d]
    if c.empty: c=t[t.d.str.endswith(d[-5:])&(t.d.str.len()>=len(d)-1)&(t.d.str.len()<=len(d)+1)]
    if c.empty: return None,'szám nem található a lapon'
    W=(t.left+t.width).max(); colw=W/ncol
    c=c.assign(hasab=(c.left+c.width)//colw+1)
    if len(c)>1 and (c.hasab==col).any(): c=c[c.hasab==col]
    if len(c)>1 and y_nyers is not None: c=c.iloc[(c.top-y_nyers).abs().argsort()[:1]]
    ph=c.iloc[0]; cx=ph.left+ph.width/2
    G=hasabok(t,(kotet,resz,p))
    bal=max([b for a,b in G if b<=ph.left]+[0]); jobb=min([a for a,b in G if a>=ph.left+ph.width]+[W+5])
    w=t[(t.left>=bal-3)&(t.left+t.width<=jobb+3)&(t.top>ph.top-ph.height*30)&(t.top<ph.top+ph.height*30)].sort_values(['top','left'])
    L=[]
    for _,r in w.iterrows():
        cy=r.top+r.height/2
        for s in L:
            if abs(s['cy']-cy)<max(10,r.height*0.6): s['w'].append(r); break
        else: L.append(dict(cy=cy,w=[r]))
    L.sort(key=lambda s:s['cy'])
    if not L: return None,'nincs sor'
    starts=np.array([min(x.left for x in s['w']) for s in L])
    mh=float(np.median(w.height)) if len(w) else 25.0; Lm=np.percentile(starts,10); beh=max(10,0.45*mh)
    i=min(range(len(L)),key=lambda k:abs(L[k]['cy']-(ph.top+ph.height/2)))
    j=i
    while j>=0 and starts[j]>Lm+beh: j-=1
    sz=lambda s:' '.join(x.text for x in sorted(s['w'],key=lambda x:x.left))
    if j<0 or i-j>5: return dict(elso_sor=None,szoveg=' '.join(sz(L[k]) for k in range(max(0,i-4),i+1)),sorok=0,hasab=(bal,jobb)),'tételkezdet nem azonosítható'
    return dict(elso_sor=sz(L[j]),szoveg=' '.join(sz(L[k]) for k in range(j,i+1)),sorok=i-j+1,hasab=(bal,jobb)),'ok'
