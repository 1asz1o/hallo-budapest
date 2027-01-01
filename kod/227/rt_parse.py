# 227 – Budapesti részvénytársaságok 1906–1909 (BSK 41, 45, 47, 50), 2. tábla: tőke, osztalék, nyereség
import json,re,collections
D=json.load(open('/home/claude/fs/rt/tabla2_szoveg.json'))
NUM=re.compile(r'^-?\d{1,3}(?:[.,]\d{3})*$')
def val(tok):
    t=tok.replace("'",'').replace('’','')
    if not NUM.match(t): return None
    neg=t.startswith('-'); t=t.lstrip('-').replace(',','').replace('.','')
    return -int(t) if neg else int(t)
SEQ=None
def left_rows(t,grp):
    rows={}
    for l in t.split('\n'):
        l2=l.strip(' :■•í;|I').strip()
        g=re.match(r'^((?:I{1,3}|IV|V|VI)\.\s+[A-ZÁÉÍÓÖŐÚÜŰ][^\d]{3,60}|[A-E]\)\s+[A-ZÁÉ][^\d]{3,50}|\d{1,2}\.\s+[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű][^\d]{3,70})\.?$',l2)
        if g: grp.append(g.group(1).strip(' .:')); continue
        m=re.match(r'^[^\d]{0,2}(\d{1,3})\s+(.+?)\s+(1[789]\d\d)(?=\D|1[89]\d\d)(.*)$',l2)
        if not m and SEQ is not None:
            m2=re.match(r'^()([„"A-ZÁÉÍÓÖŐÚÜŰ].+?)\s+(1[789]\d\d)(?=\D|1[89]\d\d)(.*)$',l2)
            if m2 and not re.match(r'(?i)összesen',l2):
                SEQ[0]+=1; m=m2
        if not m: continue
        no=int(m.group(1)) if m.group(1) else SEQ[0]; name=re.sub(r'[ .…]{2,}$','',m.group(2)).strip(' .…'); name=re.sub(r'\s*\.{2,}.*$','',name).strip()
        tail=m.group(4)
        caps=[val(x) for x in re.findall(r'\d{1,3}(?:[.,]\d{3}){1,3}',tail)]
        caps=[c for c in caps if c]
        cap=max(caps) if caps else None
        if cap and cap>100_000_000: cap=None
        dv=re.findall(r"(\d{1,2})\s?[-'’·.]\s?(\d{2}|—|-)\s*$",tail)
        div=float(dv[-1][0]+'.'+(dv[-1][1] if dv[-1][1].isdigit() else '0')) if dv else None
        if re.search(r'[—-]\s*[—-]\s*[o0]\s?[-—]\s?—?\s*$',tail): div=0.0
        rows[no]=dict(becsult=not bool(m.group(1)),no=no,nev=name,alapitas=int(m.group(3)),toke=cap,osztalek_pct=div,csoport=' / '.join(grp[-2:]) if grp else '')
    return rows
def right_rows(t):
    rows={}
    for l in t.split('\n'):
        toks=l.replace('—','— ').split()
        if len(toks)<3: continue
        last=re.sub(r'\D','',toks[-1])
        if not last or not toks[-1][-1].isdigit() or len(last)>3: continue
        no=int(last); body=toks[:-1]
        vals=[]
        for x in body:
            if re.fullmatch(r'[—\-–_]+\.?',x): vals.append(0); continue
            v=val(x.strip('.'))
            if v is not None: vals.append(v)
        if len(vals)>=3: rows.setdefault(no,vals)
    return rows
OUT={}
for y,pages in D.items():
    L={};R={};grp=[]
    for pno,t in pages:
        lr=left_rows(t,list(grp)); rr=right_rows(t)
        nyear=len(re.findall(r'\b1[789]\d\d[ .]',t))
        if len(rr)>max(len(lr),nyear//2): R.update({k:v for k,v in rr.items() if k not in R})
        else:

            nnum=len(re.findall(r'^\D{0,3}\d{1,3}\s+[A-ZÁÉÍÓÖŐÚÜŰ„"]',t,re.M))
            SEQ=[max(L) if L else 0] if nnum==0 else None
            L.update(left_rows(t,grp)); SEQ=None
    for no,r in L.items():
        v=None if r.get('becsult') else R.get(no)
        if v:
            r['athozat'],r['folyo_nyereseg'],r['merleg_szerint']=v[0],v[1],v[2]
            # ellenőrzés: áthozat + folyó = mérleg szerint (veszteségnél előjelek)
            ok=abs(abs(v[0])+abs(v[1])-abs(v[2]))<=2 or abs(v[0]-v[1]-v[2])<=2 or abs(-v[0]+v[1]-v[2])<=2
            r['osszeg_ok']=ok
            if not ok: r['folyo_nyereseg']=None
    OUT[y]=L
    n=len(L); mx=max(L) if L else 0
    print(y,'sorok',n,'legnagyobb sorszám',mx,'nyereséggel',sum('folyo_nyereseg' in r for r in L.values()),'összeg ok',sum(r.get('osszeg_ok',False) for r in L.values()),'tőke',sum(r['toke'] is not None for r in L.values()))
json.dump(OUT,open('/home/claude/fs/rt/rt_1906_1909.json','w'),ensure_ascii=False,indent=0)
