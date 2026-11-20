# 037 – az 1929-es szaknévsor (PDF 485–816. o.) feldolgozása: rovatok + tételek, összekötés a betűrendes táblával
import json,glob,re,os,sys,csv,collections,difflib,unicodedata
sys.path.insert(0,'/home/claude/work/code'); sys.argv=['x']
import parse4 as P
SRC='/home/claude/work/full/1929sz'
ROMAN=re.compile(r'(?<![\w])([IVX]{1,4}|[1lI][.,]?)\s?[.,]\s?[A-ZÁÉÍÓÖŐÚÜŰ]')
SUB=re.compile(r'^\s*[a-zA-Z]\)\s')
LASD=re.compile(r'^\W*\(?\s*\S{0,2}[áa]sd\b',re.I)
def phones(t):
    t=P.auto_fix(t)[0]
    out=[]
    for m in P.PH.finditer(t):
        k=P.NORM.get(m.group(2),m.group(2)); a=m.group(3).translate(P.DG); b=m.group(4).translate(P.DG)
        out.append((k,f'{a}-{b}',m.start()))
    return out
def is_heading(l,prev):
    t=l['text'].strip(); h=l['b']-l['t']
    if not t or len(t)>70 or phones(t) or ROMAN.search(t): return False
    if LASD.match(t): return False
    if re.search(r'\d{2,}',t): return False
    if t.isupper() and len(t)>=4: return True
    if SUB.match(t) and h>=26: return True
    if h>=29 and l['conf']>=60 and t[0].isupper(): return True
    return False
def pages():
    for f in sorted(glob.glob(SRC+'/p*.json')):
        d=json.load(open(f))
        yield d
def clean_line(l):
    t=l['text'].strip(); h=l['b']-l['t']
    return t,h
def fold(s): return re.sub(r'[^a-z]','',''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn'))
def cand(l):
    t,h=clean_line(l)
    if not t or len(t)>60 or phones(t) or ROMAN.search(t) or re.search(r'\d',t) or LASD.match(t): return False
    if re.search(r'\b(u|út|krt|tér)\.',t): return False
    return (h>=28 and l['conf']>=55) or (t.isupper() and len(t)>=4)
def parse(accept=None):
    rows=[]; main=''; rov=''; lasd=collections.defaultdict(list); heads=[]; state={'last':'','main_ok':False}
    for d in pages():
        pg=d['page']
        for c in d.get('cols',[]):
            L=[l for l in c['lines'] if l['text'].strip()]
            if L and ('névsor' in L[0]['text'].lower() or L[0]['conf']<50): L=L[1:]
            cur=None; i=0
            def flush():
                nonlocal cur
                if cur: rows.append(cur); cur=None
            while i<len(L):
                l=L[i]; t=l['text'].strip()
                if cand(l):
                    j=i; buf=[]
                    while j<len(L) and j<i+4 and cand(L[j]):
                        buf.append(L[j]['text'].strip()); j+=1
                        if buf[-1].endswith('.') or buf[-1].isupper(): break
                    nxt=L[j] if j<len(L) else None
                    ends=buf[-1].endswith('.') or buf[-1].isupper()
                    okn = nxt is None or nxt['l']<30 or LASD.match(nxt['text'].strip()) or cand(nxt)
                    H=re.sub(r'-\s+','',' '.join(buf)).strip(' .,'); H=re.sub(r'\s+',' ',H); H=re.sub(r'^[^A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű]+','',H); H=re.sub(r'[\s.,!?:;|\]\[]+$','',H)
                    issub=bool(SUB.match(H))
                    fk=fold(SUB.sub('',H))[:4]
                    if ends and okn and accept is not None:
                        ends = (pg,c['col'],i) in accept or (issub and bool(main) and state['main_ok'])
                    if ends and okn:
                        flush()
                        if not issub: state['last']=fk; state['main_ok']=H.isupper()
                        if H.isupper(): main=H.capitalize(); rov=main
                        elif SUB.match(H): rov=(main+' – ' if main else '')+SUB.sub('',H)
                        else: rov=H; main=main if False else ''
                        heads.append((pg,c['col'],i,H,issub)); i=j; continue
                if LASD.match(t):
                    flush(); lasd[rov].append(t); i+=1; continue
                if l['l']<30 or cur is None:
                    flush(); cur=dict(page=pg,col=c['col'],rovat=rov,lines=[t],conf=[l['conf']])
                else:
                    cur['lines'].append(t); cur['conf'].append(l['conf'])
                i+=1
            flush()
    return rows,lasd,heads
def entry(r):
    raw=' '.join(r['lines']); raw=re.sub(r'-\s+(?=[a-záéíóöőúüű])','',raw)
    raw=P.auto_fix(raw)[0]
    ph=phones(raw)
    body=raw[:ph[0][2]] if ph else raw
    try: ker,utca,hsz,head=P.addr(body)
    except Exception: ker,utca,hsz,head='','','',body
    name=head.split(',')[0].strip() if head else body.split(',')[0]
    return dict(page=r['page'],col=r['col'],rovat=r['rovat'],nev=name,leiras=head,kerulet=ker,utca=utca,hazszam=hsz,
                kozpont=ph[0][0] if ph else '',szam=ph[0][1] if ph else '',tovabbi_szam=' '.join(f'{k} {s}' for k,s,_ in ph[1:]),
                conf=round(sum(r['conf'])/len(r['conf'])),raw=raw)
if __name__=='__main__':
    _,_,cands=parse()
    JUNK=re.compile(r'\d|Hirdet|—|_|tárcsáz|központ|r\.-t|R\.-T|\bdr\b|okl\.|Társa|Tsa\b|kir\.|cégtul|Fiók|[!?:"\[\]()]|\bTV\b|\bVI\b|\bIV\b|\bV\b')
    def good(H):
        if JUNK.search(H): return False
        w=H.split()
        if not w or not w[0][0].isupper(): return False
        if H.isupper(): return len(H)>=2 and all(len(x)>=2 or x in ('A','ÉS') for x in w) and not any(len(set(x))<=2 and len(x)>4 for x in w)
        return len(H)>=5
    def hk(H):
        t=H.lower().replace('ö','o{').replace('ő','o{').replace('ü','u{').replace('ű','u{')
        t=re.sub(r'cs','c{',t); t=re.sub(r'gy','g{',t); t=re.sub(r'sz','s{',t); t=re.sub(r'zs','z{',t); t=re.sub(r'ny','n{',t); t=re.sub(r'ty','t{',t); t=re.sub(r'ly','l{',t)
        t=unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode()
        return re.sub(r'(.)\1',r'\1',re.sub(r'[^a-z{]','',t))[:3]
    nc=[(p,c,i,H) for p,c,i,H,sub in cands if not sub and good(H)]
    keys=[hk(H) for *_,H in nc]
    # leghosszabb nem csökkenő részsorozat (ábécérend) -> valódi rovatcímek
    import bisect
    tails=[];tidx=[];prev=[-1]*len(keys)
    for k,key in enumerate(keys):
        j=bisect.bisect_right([keys[t] for t in tidx],key)
        if j==len(tidx): tidx.append(k)
        else: tidx[j]=k
        prev[k]=tidx[j-1] if j>0 else -1
    seq=[];k=tidx[-1] if tidx else -1
    while k>=0: seq.append(k); k=prev[k]
    accept={nc[k][:3] for k in seq}
    # árva alcímek (a)…) mentése: a közvetlenül előttük álló CAPS főcímet befogadjuk, ha ábécérendben a helyén van
    K=hk
    acc_sorted=sorted([(nc[k][0],nc[k][1],nc[k][2],keys[k]) for k in seq])
    last_main=None
    for p,c,i,H,sub in cands:
        if not sub: last_main=(p,c,i,H); continue
        if last_main and last_main[:3] not in accept and last_main[3].isupper() and not re.search(r'\d|—|Hirdet',last_main[3]):
            pos=(last_main[0],last_main[1],last_main[2]); kk=K(last_main[3])
            before=[a[3] for a in acc_sorted if a[:3]<pos]; after=[a[3] for a in acc_sorted if a[:3]>pos]
            nsub=sum(1 for q in cands if q[4] and q[:3]>pos and q[:3]<(pos[0]+2,0,0))
            if ((not before or before[-1]<=kk) and (not after or kk<=after[0])) or nsub>=3: accept.add(pos); acc_sorted=sorted(acc_sorted+[pos+(kk,)])
    print('jelolt fejlec',len(nc),'elfogadott',len(accept))
    rows,lasd,heads=parse(accept)
    E=[entry(r) for r in rows]
    E=[e for e in E if e['szam'] or e['utca']]
    print('tetelek',len(E),'rovatok',len({e['rovat'] for e in E}))
    c=collections.Counter(e['rovat'] for e in E); print(c.most_common(40))
    json.dump(dict(E=E,lasd=lasd,heads=heads),open('/home/claude/work/sz/szak.json','w'),ensure_ascii=False)
