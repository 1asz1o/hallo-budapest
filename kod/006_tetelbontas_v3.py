import re,glob,csv,sys,json
import parse as P, parse2 as P2
EX29=r'(A?Aut|Ant|Avt|Áut|J|Jj|j|A?L|▲L|A?U|▲U|K|Lá|La|Lő|T|Kr)'
PH={'1929':re.compile(r'(?<![\w-])'+EX29+r'\.?\s+(\d{1,3})\s?[-–—]\s?(\d{2})(?!\d)'),
    '1947':re.compile(r'(?<![\d/])([O0©@®&*xX(]{0,2})\s?(\d{3})\s?[-–—]\s?(\d{3})(?!\d)')}
NORM={'Ant':'Aut','Avt':'Aut','Áut':'Aut','AAut':'Aut','Jj':'J','j':'J','AL':'▲L','AU':'▲U','La':'Lá'}
SUBK=r'(Lakás[a]?|Főnök|Iroda|Városi iroda|Üzlet|Gyár|Raktár|Telep|Műhely|Fiók\w*|Igazgató\w*|Üzem|Központ\w*|Rendel\w*|Nyári lak\w*|Villa)'
FIX=[(r'\b(VIL|Vil|VIl)\b','VII'),(r'\b(Il|ll|IL)\b(?=[.,]? [A-ZÁÉÍÓÖŐÚÜŰ])','II'),(r'\b(TV|lV|1V)\b(?=[.,]? [A-ZÁÉÍÓÖŐÚÜŰ])','IV'),(r'(?<=[,.)] )[1l]\.(?= [A-ZÁÉÍÓÖŐÚÜŰ])','I.'),
     (r'\b(VIIL|VIll|Vill|VIIl)\b','VIII'),(r'\b(lX|1X)\b','IX'),(r'\bV1\b','VI'),(r'\bX1\b','XI'),(r'-(n|ü|a)\.(?= ?\d)','-u.')]
def addr(body):
    body=re.sub(r'- ?(?='+P.STREET+r'\b)','-',body); body=re.sub(r'([a-záéíóöőúüű])- ([a-záéíóöőúüű])',r'\1\2',body)
    for a,b in FIX: body=re.sub(a,b,body)
    body=body.strip(' ,.:'); m=None
    for m in P.ADDR.finditer(body): pass
    if m: return m.group(1) or '',m.group(2).strip(),m.group(4).rstrip('.,'),body[:m.start()].strip(' ,.'),body
    return '','','',body,body
def rows(vol,indir):
    ph=PH[vol]; out=[]; n=0
    for e in P2.entries(indir):
        raw=' '.join(e['lines']); n+=1; eid=f"{vol}-{e['page']:04d}-{e['col']}-{e['y']:05d}"
        base=dict(id=eid,page=e['page'],col=e['col'],y=e['y'],conf=round(min(e['conf'])),sorok=len(e['lines']),raw=raw)
        ms=list(ph.finditer(raw))
        if not ms:
            out.append(dict(base,type='utalo' if P.XREF.match(raw) or re.search(r'\blásd\b',raw) else 'szam_nelkul')); continue
        segs=[]; prev=0
        for i,m in enumerate(ms):
            seg=raw[prev:m.start()]
            if i>0 and not re.search(SUBK,seg) and not P.ADDR.search(seg): segs[-1]['tovabbi'].append(m); prev=m.end(); continue
            segs.append(dict(text=seg,m=m,tovabbi=[])); prev=m.end()
        for i,s in enumerate(segs):
            m=s['m']; r=dict(base)
            if vol=='1929': r['kozpont']=NORM.get(m.group(1),m.group(1)); r['szam']=m.group(2)+'-'+m.group(3); r['jel']=''
            else: r['kozpont']=''; r['szam']=m.group(2)+'-'+m.group(3); r['jel']=m.group(1)
            r['tovabbi_szam']=', '.join(x.group(0).strip() for x in s['tovabbi'])
            r['kerulet'],r['utca'],r['hazszam'],head,body=addr(s['text'])
            sb=P.SUBURB.search(body); r['telepules']=sb.group(1) if sb else ('Budapest' if r['kerulet'] else '')
            if i==0 and e['start_ok'] and not re.match(SUBK,head): r['type']='fo'; r['nev'],r['jelleg']=P.split_name(head); r['szulo']=''
            else: r['type']='al'; r['nev']=''; r['jelleg']=head; r['szulo']=eid if i>0 else ''; r['id']=eid+(f"-{i}" if i>0 else '')
            r['lakas']='1' if re.search(r'\b[Ll]ak(ása|ás|\.)',s['text']) else '0'
            out.append(r)
    return out
COLS=['id','szulo','page','col','type','nev','jelleg','lakas','telepules','kerulet','utca','hazszam','kozpont','jel','szam','tovabbi_szam','sorok','conf','raw']
if __name__=='__main__':
    vol,indir,outf=sys.argv[1:4]; R=rows(vol,indir)
    w=csv.DictWriter(open(outf,'w',newline='',encoding='utf-8-sig'),COLS,delimiter=';',extrasaction='ignore',restval=''); w.writeheader(); w.writerows(R)
    E=[r for r in R if r['type'] in('fo','al')]; F=[r for r in E if r['type']=='fo']; n=len(E); pc=lambda x:round(100*x/max(1,n),1)
    viol=sum(1 for a,b in zip(F,F[1:]) if P.key(a['nev'].split(' ')[0])[:4]>P.key(b['nev'].split(' ')[0])[:4])
    print(json.dumps(dict(kotet=vol,blokk=len(set(r['id'].rsplit('-',1)[0] if r.get('szulo') else r['id'] for r in R)),tetel=n,fo=len(F),al=n-len(F),szam_nelkul=sum(r['type']=='szam_nelkul' for r in R),
      kerulet_pct=pc(sum(bool(r['kerulet']) for r in E)),utca_pct=pc(sum(bool(r['utca']) for r in E)),hely_pct=pc(sum(bool(r['telepules']) for r in E)),
      nev_ures_pct=round(100*sum(not r['nev'] for r in F)/max(1,len(F)),1),abc_sertes_pct=round(100*viol/max(1,len(F)),1)),ensure_ascii=False))
