# 077 – OCR-alapú kötetek (1936-tól) tételbontása: hívószám 1-234-56 alakban, kerületek I–XIV
import re,sys,csv,json,collections
import parse2 as P2, parse4 as P4
ROMS=('I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX','XXI','XXII')   # 1950-től Nagy-Budapest
def droman(t):
    t=t.replace('H','II').translate(str.maketrans('ÍíÌvil1LT[','IIIVIIIIII'))
    return t if t in ROMS else None
P4.droman=droman
# hívószám: központjel (1/2/3) – 3 jegy – 2 jegy; OCR-tűrő számjegyek
D=r'[\dOolIÓó]'
PH=re.compile(r'(?<![\w/-])(?:[0OQ©®]\s?)?([123lI])\s?[-–—~]\s?('+D+r'{3})\s?[-–—~]\s?('+D+r'{2})('+D+r'?)(?!\d)')
DG=str.maketrans('OolIÓó','001100')
PH45=re.compile(r'(?<![\w/-])(?:[0OQ©®(]\s?|[\dOQ©®(]{1,2}(?='+D+r'{3}\s?[-–—~]))?('+D+r'{3})\s?[-–—~]\s?('+D+r'{3})('+D+r'{0,2})(?![\d])')   # 1945 után: 6 jegyű szám (123-456), ○ jellel
def num(m,ev):
    if ev>=1945: return (m.group(1)+'-'+m.group(2)).translate(DG), bool(re.search('[OolIÓó]',m.group(1)+m.group(2)) or m.group(3))
    return (m.group(1)+'-'+m.group(2)+'-'+m.group(3)).translate(DG), bool(re.search('[OolIÓó]',m.group(0)) or m.group(4))
SUBK=P4.SUBK
NEWN=re.compile(r'^[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]{2,}(?:-[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]+)?,?\s(?:dr\.\s)?[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]{2,}')
NOTN={'Lakása','Lakás','Iroda','Irodája','Üzlete','Gyára','Raktára','Telepe','Fióküzlete','Igazgatója','Igazgatóság','Pénztár','Könyvelés','Titkárság','Osztály','Elnök','Elnöke','Szerkesztőség','Kiadóhivatal','Nyomda','Műhely','Műhelye','Üzem','Üzeme','Központ','Rendelő','Rendelője','Villa','Nyári','Igazgató','Titkár','Főnök','Főnöke','Vezérigazgató','Ugyanott'}
RV={'vni':'VIII','vili':'VIII','Vili':'VIII','VilI':'VIII','vm':'VIII','Vm':'VIII','VIH':'VIII','VHI':'VIII','vin':'VIII','VIn':'VIII',
    'VH':'VII','VU':'VII','vii':'VII','Vii':'VII','VIL':'VII','Vil':'VII','VL':'VI','Vl':'VI','vi':'VI','ív':'IV','Ív':'IV','iv':'IV','TV':'IV',
    'in':'III','IH':'III','Hl':'III','11':'II','Il':'II','ll':'II','II':'II','XTV':'XIV','XlV':'XIV','XIY':'XIV','XL':'XI','Xl':'XI','XH':'XII','Xll':'XII','Xl1':'XII','!':'I','I!':'II','1!':'II'}
RVX=re.compile(r'(?<![\w])('+'|'.join(sorted(map(re.escape,RV),key=len,reverse=True))+r')(?:[.,]\s?|\s)(?=[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű])')
def prenorm(t):
    t=re.sub(r'([a-záéíóöőúüű])-\s+\S\s+([a-záéíóöőúüű])',r'\1\2',t)            # elválasztás + bal szélről bevérző 1 karakter
    t=re.sub(r'([A-Za-záéíóöőúüű])-\s+\S\s+(u\.|út|tér|krt)',r'\1-\2',t)
    return RVX.sub(lambda m:RV[m.group(1)]+'. ',t)
def rows(indir,ev):
    out=[]
    for e in P2.entries(indir):
        raw=P4.clean_text(prenorm(' '.join(e['lines']))); eid=f"{ev}-{e['page']:04d}-{e['col']}-{e['y']:05d}"
        base=dict(id=eid,page=e['page'],col=e['col'],y=e['y'],conf=round(min(e['conf'])),sorok=len(e['lines']),raw=raw,start_ok=e['start_ok'])
        ms=list((PH45 if int(ev)>=1945 else PH).finditer(raw))
        if not ms:
            out.append(dict(base,type='utalo' if re.search(r',? [l1I]\. [A-ZÁÉÍÓÖŐÚÜŰ]',raw) and len(raw)<140 else 'szam_nelkul')); continue
        prev=0; main=None; mainnev=''
        for i,m in enumerate(ms):
            seg=raw[prev:m.start()]; prev=m.end()
            if i>0 and re.match(r'^\W*helyett\W*$',seg) and out:           # „2-921-27 helyett: 1-178-78” – számcsere
                out[-1]['szam_regi']=out[-1]['szam']; out[-1]['szam']=num(m,int(ev))[0]; continue
            r=dict(base); sz,bz=num(m,int(ev)); r['szam']=sz; r['szam_bizonytalan']='1' if bz else ''
            k,u,h,head=P4.addr(seg)
            mm=re.match(r'^([IVXLlTHi1ÍívÌ\[!]{1,5})[.,!]?\s+(.+)$',u)        # pont nélküli kerületjel az utcanév elején: „VII Rákóczi-út”
            if not k and mm and droman(mm.group(1).replace('!','I')): k,u=droman(mm.group(1).replace('!','I')),mm.group(2)
            if not k and int(ev)>=1950:                   # Nagy-Budapest: „XIX. Kispest, Ady Endre-u. 5.”
                mk=re.search(r'(?<![\w])([IVXLlTHi1ÍívÌ]{1,6})[.,]\s*(?:'+P4.SUBURB.pattern+r')',seg)
                if mk and droman(mk.group(1)): k=droman(mk.group(1))
            r.update(kerulet=k,utca=u,hazszam=h)
            sb=P4.SUBURB.search(seg); r['telepules']=sb.group(0) if sb else ('Budapest' if k else '')
            h0=re.sub(r'^[\W_]+','',head); h0=re.sub(r'^(?:[A-ZÁÉÍÓÖŐÚÜŰ1l]|[IÍl1]\.)\s+(?=[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű])','',h0)   # bal szélről bevérző egybetűs zaj
            uj=(i>0 and main and NEWN.match(h0) and not SUBK.match(h0) and h0.split()[0].rstrip(',') not in NOTN
                and P4.fold(h0)[:1]==P4.fold(mainnev)[:1])                        # összeolvadt tétel: új előfizető neve ugyanazzal a kezdőbetűvel
            if (i==0 and e['start_ok'] and not SUBK.match(head) and re.match(r'^[A-ZÁÉÍÓÖŐÚÜŰ]',h0)) or uj:
                r['type']='fo'; r['nev'],r['jelleg']=P4.split_name(h0)
                if uj: r['id']=eid+f"-{i}"; r['megj']='osszeolvadt_szetvalasztva'
                main=r['id']; mainnev=r['nev']
            elif i==0 and not e['start_ok']:
                r['type']='folytatas'; r['nev']=''; r['jelleg']=head
            else:
                r['type']='al'; r['nev']=''; r['jelleg']=head; r['szulo']=main or ''; r['id']=eid+f"-{i}"
            r['lakas']='1' if re.search(r'\b[Ll]ak(ása|ás|\.)',seg) else '0'
            out.append(r)
    return out
if __name__=='__main__':
    indir,ev,dst=sys.argv[1],sys.argv[2],sys.argv[3]
    R=rows(indir,ev)
    cols=['id','page','col','y','type','szulo','nev','jelleg','lakas','telepules','kerulet','utca','hazszam','szam','szam_bizonytalan','szam_regi','sorok','conf','raw']
    w=csv.DictWriter(open(dst,'w',newline='',encoding='utf-8-sig'),cols,delimiter=';',extrasaction='ignore'); w.writeheader(); w.writerows(R)
    # geokódoló-bemenet (075): fő- és altételek, a régi (1917-es) mezőnevekkel
    TT=[]; par={}
    for r in R:
        if r['type']=='fo': par[r['id']]=r
        if r['type'] not in('fo','al','folytatas'): continue
        p=par.get(r.get('szulo','')) if r['type']=='al' else None
        nev=(r.get('nev') or '') if r['type']=='fo' else ((p['nev'] if p else '')+' – '+(r.get('jelleg') or '')).strip(' –')
        teljes=(nev+', '+r['jelleg']).strip(' ,') if r['type']=='fo' and r.get('jelleg') else nev
        u=re.sub(r'-krt$','-körút',re.sub(r'-u$','-utca',r['utca'] or ''))
        bp=bool(r['kerulet']) or (r['telepules'] in('','Budapest') and bool(u))
        TT.append(dict(oldal=int(r['page']),y=int(r['y']),hasab=int(r['col']),szakasz='budapest' if (bp and r['telepules'] in('','Budapest')) or (int(ev)>=1950 and r['kerulet']) else 'kornyek',szam=r['szam'],
             nev=nev,teljes_nev=teljes,kerulet=r['kerulet'],cim=(u+' '+r['hazszam']).strip() if u else '',tipus=r['type'],telepules=r['telepules'],id=r['id'],lakas=r['lakas']))
    json.dump(TT,open(dst.replace('.csv','.json'),'w'),ensure_ascii=False)
    c=collections.Counter(r['type'] for r in R); E=[r for r in R if r['type'] in('fo','al')]; n=max(1,len(E))
    print(json.dumps(dict(ev=ev,tipusok=c,kerulet_pct=round(100*sum(bool(r['kerulet']) for r in E)/n,1),utca_pct=round(100*sum(bool(r['utca']) for r in E)/n,1),
      kerulet_eloszlas=collections.Counter(r['kerulet'] for r in E).most_common(16)),ensure_ascii=False))
