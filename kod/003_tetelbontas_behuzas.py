import re,glob,csv,sys,json,numpy as np,collections
import parse as P
NOISE=re.compile(r'^[^\wÁÉÍÓÖŐÚÜŰáéíóöőúüű]+$')
def line_left(l):
    for w,x in zip(l['text'].split(),l['wl']):
        if not NOISE.match(w): return x
    return l['l']
def clean(t): return re.sub(r'\s+[!|/\[\]:;"„”\'’`)(]+\s*$','',t).strip()
def entries(indir):
    for f in sorted(glob.glob(indir+'/p*.json')):
        d=json.load(open(f))
        for c in d['cols']:
            L=[l for l in c['lines'] if l['conf']>=35 and len(l['text'])>=3 and re.search(r'[A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű0-9]{2}',l['text'])]
            if len(L)<10: continue
            lefts=np.array([line_left(l) for l in L],float); hts=np.median([l['b']-l['t'] for l in L])
            base=np.percentile(lefts,12); near=lefts[lefts<base+4*hts]
            lo,hi=base,base+hts
            for _ in range(10):                                   # 2-közép a bal szélekre: tételkezdet / behúzott folytatás
                a=near[np.abs(near-lo)<=np.abs(near-hi)]; b=near[np.abs(near-lo)>np.abs(near-hi)]
                if len(a): lo=a.mean()
                if len(b): hi=b.mean()
            thr=(lo+hi)/2 if hi-lo>0.3*hts else lo+0.5*hts
            cur=None
            for l,x in zip(L,lefts):
                t=clean(l['text'])
                start=x<thr and re.match(r'^[\W_]*[A-ZÁÉÍÓÖŐÚÜŰ„"]',t) is not None
                if start or cur is None:
                    if cur: yield cur
                    cur=dict(page=d['page'],col=c['col'],y=l['t'],lines=[t],conf=[l['conf']],start_ok=start)
                else: cur['lines'].append(t); cur['conf'].append(l['conf'])
            if cur: yield cur
def fields(vol,e):
    c=P.CFG[vol]; raw=' '.join(e['lines']); r=dict(page=e['page'],col=e['col'],y=e['y'],raw=raw,conf=round(min(e['conf']),0),sorok=len(e['lines']))
    ph=re.compile(c['phone'].pattern.replace(r'\s*[.,:;!|\]\)]*\s*$',''))
    ms=list(ph.finditer(raw))
    if not ms:
        r.update(type='utalo' if P.XREF.match(raw) or re.search(r'\blásd\b',raw) else 'szam_nelkul',nev='',jelleg='',lakas='',telepules='',kerulet='',utca='',hazszam='',kozpont='',szam='',tovabbi_szam=''); return r
    m=ms[0]; body=raw[:m.start()]
    if c['exch']: r['kozpont']=m.group(1); r['szam']=m.group(2)+'-'+m.group(3)
    else: r['kozpont']=''; r['szam']=m.group(1)+'-'+m.group(2)
    r['tovabbi_szam']=str(len(ms)-1) if len(ms)>1 else ''
    body=re.sub(r'- ?(?='+P.STREET+r'\b)','-',body); body=re.sub(r'([a-záéíóöőúüű])- ([a-záéíóöőúüű])',r'\1\2',body)
    for pat,rep in [(r'\b(VIL|Vil|VIl)\b','VII'),(r'\b(Il|ll|IL)\b(?=[.,]? [A-ZÁÉÍÓÖŐÚÜŰ])','II'),(r'\b(TV|lV|1V)\b(?=[.,]? [A-ZÁÉÍÓÖŐÚÜŰ])','IV'),(r'(?<=, )[1l]\.(?= [A-ZÁÉÍÓÖŐÚÜŰ])','I.'),(r'\b(VIIL|VIll|Vill|VIIl)\b','VIII'),(r'\b(lX|1X)\b','IX'),(r'\bV1\b','VI'),(r'\bX1\b','XI')]:
        body=re.sub(pat,rep,body)
    body=body.strip(' ,.'); a=None
    for a in P.ADDR.finditer(body): pass
    if a: r['kerulet']=a.group(1) or ''; r['utca']=a.group(2).strip(); r['hazszam']=a.group(4).rstrip('.,'); head=body[:a.start()].strip(' ,.')
    else: r['kerulet']=r['utca']=r['hazszam']=''; head=body
    s=P.SUBURB.search(body); r['telepules']=s.group(1) if s else ('Budapest' if r['kerulet'] else '')
    r['type']='al' if P.SUB.match(head) or not e['start_ok'] else 'fo'
    r['nev'],r['jelleg']=P.split_name(head) if r['type']=='fo' else ('',head)
    r['lakas']='1' if re.search(r'\blak(ása|ás|\.)',body) else '0'
    return r
if __name__=='__main__':
    vol,indir,out=sys.argv[1:4]; rows=[fields(vol,e) for e in entries(indir)]
    cols=['page','col','y','type','nev','jelleg','lakas','telepules','kerulet','utca','hazszam','kozpont','szam','tovabbi_szam','sorok','conf','raw']
    w=csv.DictWriter(open(out,'w',newline='',encoding='utf-8-sig'),cols,delimiter=';',extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    E=[r for r in rows if r['type'] in('fo','al')]; F=[r for r in E if r['type']=='fo']; n=len(E); pc=lambda x:round(100*x/max(1,n),1)
    viol=sum(1 for a,b in zip(F,F[1:]) if P.key(a['nev'].split(' ')[0])[:4]>P.key(b['nev'].split(' ')[0])[:4])
    print(json.dumps(dict(kotet=vol,blokk=len(rows),tetel=n,fo=len(F),al=n-len(F),utalo=sum(r['type']=='utalo' for r in rows),szam_nelkul=sum(r['type']=='szam_nelkul' for r in rows),
      tobb_szam=sum(bool(r['tovabbi_szam']) for r in E),kerulet_pct=pc(sum(bool(r['kerulet']) for r in E)),utca_hazszam_pct=pc(sum(bool(r['utca']) for r in E)),
      hely_pct=pc(sum(bool(r['telepules']) for r in E)),nev_ures_pct=round(100*sum(not r['nev'] for r in F)/max(1,len(F)),1),abc_sertes_pct=round(100*viol/max(1,len(F)),1),
      sorok_atlag=round(sum(r['sorok'] for r in E)/max(1,n),2)),ensure_ascii=False))
