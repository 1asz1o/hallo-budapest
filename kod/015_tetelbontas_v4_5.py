# 1929-es kötet: tételbontás v4 – tűrőbb címfelismerés, névszabályok, névtáras utójavítás, kerületkitöltés
import re,glob,csv,sys,json,collections,unicodedata
import parse as P, parse2 as P2
from rapidfuzz import process,fuzz,distance
EX=r'(A?Aut|Ant|Avt|Áut|Ánt|Aat|ADt|Aot|Aui|Aul|Ául|Avut|Aunt|J|JJ|Jj|j|A?L|▲L|A?U|▲U|K|Lá|La|Lő|Ló|T|Kr)'
PH=re.compile(r'(?<![\w-])([*%+]?)'+EX+r'[.,]?\s+([\dOolI]{1,3})\s?[-–—]\s?([\dOolI]{2})([\dOo]?)(?![\d])')
DG=str.maketrans('OolIÓó','001100')
PH2=re.compile(r'(?<![a-záéíóöőúüű])(Aut|Ant|J|▲L|AL|L|▲U|AU|U|K|Lá)[.,]?\s+([\dOolIÓó£?á$!]{1,4})\s?[-–—]\s?([\dOolIÓóá?! ]{1,3})')
NORM={'ADt':'Aut','Aot':'Aut','Aui':'Aut','Aul':'Aut','Ául':'Aut','Avut':'Aut','Aunt':'Aut','JJ':'J','Ant':'Aut','Avt':'Aut','Áut':'Aut','Ánt':'Aut','Aat':'Aut','AAut':'Aut','Jj':'J','j':'J','AL':'▲L','AU':'▲U','La':'Lá','Lő':'Lá','Ló':'Lá'}
DMAP={'I':'I','1':'I','l':'I','i':'I','T':'I','II':'II','Il':'II','ll':'II','11':'II','IL':'II','lI':'II','1I':'II','I1':'II','H':'II','TI':'II','IT':'II',
 'III':'III','Ill':'III','IlI':'III','lll':'III','llI':'III','111':'III','HI':'III','IH':'III','IV':'IV','lV':'IV','1V':'IV','TV':'IV','iV':'IV',
 'V':'V','VI':'VI','V1':'VI','Vl':'VI','VL':'VI','Vi':'VI','VT':'VI','VII':'VII','VIl':'VII','VIL':'VII','Vil':'VII','V1I':'VII','Vll':'VII','VH':'VII','VIT':'VII','VTI':'VII',
 'VIII':'VIII','VIIl':'VIII','VIll':'VIII','Vill':'VIII','VIIL':'VIII','VIH':'VIII','VHI':'VIII','VlII':'VIII','Vlll':'VIII','VILI':'VIII','VIIT':'VIII',
 'IX':'IX','lX':'IX','1X':'IX','iX':'IX','TX':'IX','X':'X'}
TYPES={'un':'u','c':'u','0':'u','o':'u','u':'u','n':'u','nu':'u','ú':'u','ü':'u','a':'u','ut':'út','út':'út','üt':'út','át':'út','ot':'út','utca':'utca','tér':'tér','tere':'tere','ter':'tér','tór':'tér','téF':'tér','tér':'tér',
 'krt':'krt','kri':'krt','kit':'krt','körút':'körút','rkp':'rkp','rakpart':'rakpart','köz':'köz','sor':'sor','fasor':'fasor','part':'part','udvar':'udvar','lépcső':'lépcső','sétány':'sétány','körönd':'körönd','dűlő':'dűlő','liget':'liget','útja':'útja','utja':'útja'}
TY='('+'|'.join(sorted(TYPES,key=len,reverse=True))+')'
NUM=r'[.,:;—–-]{0,3}\s*(\d{1,3}(?:[/-]\d{1,3})?(?:\s?/\s?[a-z])?|ő(?=[.,]))'
A1=re.compile(r'(?<![\w])([IVXLlTHi1ÍívÌ\[]{1,5})\s?[.,]\s?((?:[A-ZÁÉÍÓÖŐÚÜŰ][\wáéíóöőúüű\'’]*\.?[ -]){0,3}[A-ZÁÉÍÓÖŐÚÜŰa-záéíóöőúüű][\wáéíóöőúüű\'’]*)\s?[- ]\s?'+TY+r'\b'+NUM)
A2=re.compile(r'((?:[A-ZÁÉÍÓÖŐÚÜŰ][\wáéíóöőúüű\'’]*[ -]){0,2}[A-ZÁÉÍÓÖŐÚÜŰ][\wáéíóöőúüű\'’]*)\s?-\s?'+TY+r'\b'+NUM)
A3=re.compile(r'(?<![\w])([IVXLlTHi1ÍívÌ\[]{1,5})\s?[.,]\s?((?:[A-ZÁÉÍÓÖŐÚÜŰ][\wáéíóöőúüű]*[ -]?)?(?:[A-ZÁÉÍÓÖŐÚÜŰ]?[\wáéíóöőúüű]*(?:erdősor|bazár|kőz|köz|árok)))'+NUM)   # típusjel nélküli közterületek
PLACES=[(r'Közp(?:\.|onti)\s?vásárcsarnok','Központi vásárcsarnok'),(r'Közp(?:\.|onti)\s?városháza','Központi városháza'),(r'Városliget','Városliget'),(r'Margitsziget','Margitsziget'),
 (r'Népsziget','Népsziget'),(r'Népliget','Népliget'),(r'Jánoshegy','Jánoshegy'),(r'Nyugati\s?p\.?\s?u','Nyugati pályaudvar'),(r'Keleti\s?p\.?\s?u','Keleti pályaudvar'),
 (r'Józsefvárosi\s?(?:teher\s?)?p\.?\s?u','Józsefvárosi pályaudvar'),(r'Ferencvárosi\s?(?:teher\s?)?p\.?\s?u','Ferencvárosi pályaudvar'),(r'Dunaparti\s?teher\s?p\.?\s?u','Dunaparti teherpályaudvar'),
 (r'Kőbánya,?\s?alsó\s?p\.?\s?u','Kőbánya alsó pályaudvar'),(r'Kőbánya,?\s?felső\s?p\.?\s?u','Kőbánya felső pályaudvar'),(r'Ferenc\s?József[- ]laktanya','Ferenc József-laktanya'),
 (r'M[űü]vésztelep','Művésztelep'),(r'(?:Uj\s)?[Ss]ertésvásártér','Sertésvásártér'),(r'Marhavásártér','Marhavásártér'),(r'Közvágóhid','Közvágóhid'),(r'Farkasréti\s?temető','Farkasréti temető'),
 (r'Németvölgy','Németvölgy'),(r'Remetehegy','Remetehegy'),(r'Svábhegy','Svábhegy'),(r'Zugliget','Zugliget'),(r'Hüvösvölgy','Hüvösvölgy'),(r'Lipótmező','Lipótmező'),(r'Csillaghegy','Csillaghegy'),
 (r'[A-ZÁÉÍÓÖŐÚÜŰ][\wáéíóöőúüű]+(?:\s[A-ZÁÉÍÓÖŐÚÜŰ][\wáéíóöőúüű]+)?-telep','')]
PLACE=re.compile(r'(?<![\w])([IVXLlTHi1ÍívÌ\[]{1,5})\s?[.,]\s?('+'|'.join('(?:'+p+')' for p,_ in PLACES)+r')')
def place_name(t):
    for p,c in PLACES:
        if re.fullmatch(p,t): return c or t
    return t
STEMMAP={}       # utcanév-tő -> teljes utcanév (az első menet gyakoriságaiból); a típusjelét vesztett utcákhoz
SUBURB=re.compile(r'\b(Ú|U)jpest|Kispest|Pest(szent)?erzsébet|Erzsébetfalva|Pestszentlőrinc|Rákospalota|Budafok|Csepel|Pestújhely|Pestujhely|Sashalom|Mátyásföld|Rákosszentmihály|Albertfalva|Kelenföld|Rákoshegy|Rákosliget|Soroksár|Budakeszi|Cinkota|Nagytétény|Békásmegyer|Pesthidegkút|Rákoscsaba|Rákoskeresztúr|Kistarcsa')
SUBK=re.compile(r'^[\W_]*(Lakás[a]?|Főnök|Iroda|Irodá\w*|Városi iroda|Üzlet\w*|Gyár\w*|Raktár\w*|Telep\w*|Műhely\w*|Fiók\w*|Igazgató\w*|Üzem\w*|Központ\w*|Rendel\w*|Nyári lak\w*|Villa\w*|Magánlak\w*|Éjjel\w*|Ugyanott|U\. ?o\.)\b')
CONN={'és','dr.','dr','özv.','ifj.','id.','br.','gr.','vitéz','lovag','báró','gróf','de','von','és társa','r.-t.','r.-t','rt.','utóda','utódai','testvérek','fivérek'}
AFTER_ES={'társa','társai','tsa','tsa.','tsai','fia','fiai','neje','fivére','testvére','veje'}
AUTO=re.compile(r'[AÁ][nu]t[oó]\w*\s+\S+\s+el[őöo]sz\S{1,2}r\s+(?:\S{1,2}\s)?\S{0,3}?([4-9]\d{2})\s?[-–—]\s?(\d{2})\s?[-–—]?\s?\S{0,3}\s+ke\S{1,2}\s+t\S{1,3}c\S{1,6}[\s.,]*')
AUTOKP={'924-90':'▲U','582-20':'Lá','482-20':'K'}
def auto_fix(raw):
    """Az «Automata állomásokról először *924-90-et kell tárcsázni» sor kivétele; az előhívó megadja a központot."""
    codes=[]
    def f(m):
        code=m.group(1)+'-'+m.group(2); codes.append(code); return ' \x01'+AUTOKP.get(code,'')+'\x01 '
    raw=AUTO.sub(f,raw)
    def g(m):
        kp=m.group(1)
        if kp: return f' {kp} {m.group(2)}-{m.group(3)}'.translate({ord('O'):'0',ord('o'):'0'})
        return ' '+m.group(0).replace('\x01','')
    raw=re.sub(r'\s*\x01([^\x01]*)\x01\s*[.,]?\s*\S{0,3}?\s?(\d{1,2})\s?[-–—]\s?([\dOo]{2})(?!\d)',g,raw)
    return raw.replace('\x01',''),codes
UJP=re.compile(r'\b[UÚ][ijl][pvnb][ec]s[tl]\b')
def droman(t):
    t=t.replace('H','II').translate(str.maketrans('ÍíÌvil1LT[','IIIVIIIIII'))
    return t if t in ('I','II','III','IV','V','VI','VII','VIII','IX','X') else None
def fold(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
def clean_text(t):
    t=re.sub(r'-\s+'+TY+r'\b(?=[.,]?\s*\d)',r'-\1',t)                              # „Eszter- u. 27” -> „Eszter-u. 27”
    t=re.sub(r'([a-záéíóöőúüű])-\s?[1Il]\.(?=\s?\d)',r'\1-u.',t)                         # „Király- 1. 53” -> „Király-u. 53”
    t=re.sub(r'\b8(?=[a-záéíóöőúüű]{2,}[- ])','S',t)                                   # „8as-u.” -> „Sas-u.”
    t=re.sub(r'([a-záéíóöőúüű]{3,})u\.(?=\s?[\dő])',r'\1-u.',t)                         # „Báthoryu. 5” -> „Báthory-u. 5”
    t=re.sub(r'([a-záéíóöőúüű])-[.,:;!|]?\s[.,:;!|]?\s?([a-záéíóöőúüű])',r'\1\2',t)       # sorvégi elválasztás (zajjal is)
    t=re.sub(r'\b([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]{3,}[aáeéiíoóöőy])út\b',r'\1-út',t)                    # „Stefániaút” -> „Stefánia-út”
    t=re.sub(r'íi|ií','i',t); t=re.sub(r'([a-z])í([a-z])(?=[a-z])',lambda m:m.group(0),t)
    return t
LABEL=re.compile(r'^\W*(?!Telefon)[A-ZÁÉÍÓÖŐÚÜŰ0-9][\wáéíóöőúüű.,\- ]{2,70}?\s?[-;]?:(?!\d)')      # „Fővárosi muzeum:”, „73. őrszoba:”
def split_name(head):
    toks=head.split(); name=[]; i=0
    while i<len(toks):
        w=toks[i]; lw=w.lower().strip(',')
        if re.match(r'^[A-ZÁÉÍÓÖŐÚÜŰ]',w) or lw in CONN or re.match(r'^(dr\.?-?né|-né)',w):
            name.append(w)
            if lw=='és' and i+1<len(toks) and toks[i+1].lower().strip(',.') in AFTER_ES: name.append(toks[i+1]); i+=1
            if w.endswith(','): break
        elif any(re.match(r'^r\.?-?t\.?,?$',x) for x in toks[i:i+3]) and len(name)<=2:      # cégnév kisbetűs köznévvel: „Diósdi kőbánya r.-t.”
            j=next(k for k in range(i,i+3) if k<len(toks) and re.match(r'^r\.?-?t\.?,?$',toks[k])); name+=toks[i:j+1]; i=j
        else: break
        i+=1
    return ' '.join(name).rstrip(','),' '.join(toks[len(name):])
def addr(body):
    m=None
    for m in A1.finditer(body): pass
    if m and droman(m.group(1)):
        return droman(m.group(1)),m.group(2).strip(' -')+'-'+TYPES[m.group(3)],re.sub(r'\s','',m.group(4)).replace('ő','5'),body[:m.start()].strip(' ,.(')
    m=None
    for m in A3.finditer(body): pass
    if m and droman(m.group(1)): return droman(m.group(1)),m.group(2).strip(' -').replace('kőz','köz'),re.sub(r'\s','',m.group(3)).replace('ő','5'),body[:m.start()].strip(' ,.(')
    if STEMMAP:                                   # kerület + ismert utcatő + elrontott típusjel + házszám
        for m in re.finditer(r'(?<![\w])([IVXLlTHi1ÍívÌ\[]{1,5})\s?[.,]\s?((?:[A-ZÁÉÍÓÖŐÚÜŰ][\wáéíóöőúüű]*\.?\s){0,2}[A-ZÁÉÍÓÖŐÚÜŰ][\wáéíóöőúüű]*?)(?:[nacoü]|-\s?[1Il]|-)?[.,:]?\s{0,2}(\d{1,3}(?:[/-]\d{1,3})?(?:\s?/\s?[a-z])?)(?=[.,\s]|$)',body):
            st=fold(m.group(2))
            if droman(m.group(1)) and st in STEMMAP: return droman(m.group(1)),STEMMAP[st],re.sub(r'\s','',m.group(3)),body[:m.start()].strip(' ,.(')
    m=None
    for m in PLACE.finditer(body): pass
    if m and droman(m.group(1)): return droman(m.group(1)),place_name(m.group(2)),'',body[:m.start()].strip(' ,.(')
    m=None
    for m in A2.finditer(body): pass
    if m: return '',m.group(1).strip(' -')+'-'+TYPES[m.group(2)],re.sub(r'\s','',m.group(3)).replace('ő','5'),body[:m.start()].strip(' ,.(')
    return '','','',body.strip(' ,.')
SHORT=re.compile(r'(?<![\w-])L[áa][.,]?\s+(\d{1,2})(?=\s*(?:$|[A-ZÁÉÍÓÖŐÚÜŰ(„]))')
def short_la(raw):
    """Lágymányos egy- és kétjegyű, kötőjel nélküli számai: őrszemmel (999-NN, 998-0N) kötőjeles alakra hozva."""
    return SHORT.sub(lambda m:'Lá 999-'+m.group(1) if len(m.group(1))==2 else 'Lá 998-0'+m.group(1),raw)
def _un(t): return re.sub(r'99[98]-0?(\d{1,2})',r'\1',t) if t else t
def unshort(out):
    for r in out:
        if r.get('kozpont')=='Lá' and re.match(r'99[89]-',r.get('szam','')): r['szam']=r['szam'][5:] if r['szam'].startswith('998-') else r['szam'][4:]; r['megj']=r.get('megj') or 'rovid_szam'
        if r.get('tovabbi_szam'): r['tovabbi_szam']=re.sub(r'Lá 99[98]-0?(\d{1,2})',r'Lá \1',r['tovabbi_szam'])
        r['raw']=re.sub(r'Lá 99[98]-0?(\d{1,2})',r'Lá \1',r['raw'])
    return out
CONT=re.compile(r'\(\s?[l1Ii]\.\s+az\s+el[őöo]z[őöo]\s+(?:has[áa]b|olda[l1])')
def link_continuations(out):
    """Hasáb tetején folytatódó tétel: az első számos blokk az előző hasáb utolsó főtételéhez kapcsolódik."""
    seen=set(); parent=None                      # parent=(id, page, col) – az utolsó főtétel, illetve amit egy folytatás örökölt
    i=0
    while i<len(out):
        j=i
        while j<len(out) and out[j]['blk']==out[i]['blk']: j+=1
        B=out[i:j]; r0=B[0]; key=(r0['page'],r0['col'])
        if any(r['type'] in('fo','al') for r in B):
            first=key not in seen; seen.add(key); raw=r0['raw']
            prevcol=(r0['page'],r0['col']-1) if r0['col']>1 else (r0['page']-1,3)
            cont=first and parent and (parent[1],parent[2])==prevcol and not re.search(r'Tele[ft]on|Tel\.',raw[:200]) and (
                 CONT.search(raw[:140]) or re.match(r'^[\W_]*(?:[IVX]{1,5}[.,]\s+[A-ZÁÉÍÓÖŐÚÜŰ]|\d{1,3}\.\s?(?:sz\.|[öőoó]rsz))',raw)
                 or (not r0['start_ok'] and (SUBK.match(raw) or LABEL.match(raw) or re.search(r'lakása',raw[:70]))))
            if cont:
                for r in B:
                    if r['type'] in('fo','al'):
                        if r['type']=='fo': r['jelleg']=(r.get('nev','')+' '+r.get('jelleg','')).strip(); r['nev']=''; r['type']='al'
                        r['szulo']=parent[0]; r['megj']='folytatas'
                parent=(parent[0],r0['page'],r0['col'])
            else:
                for r in B:
                    if r['type']=='fo' and not r.get('szulo'): parent=(r['id'],r['page'],r['col'])
        i=j
    return out
def rows(indir):
    out=[]
    E=[]
    for e in P2.entries(indir):                    # a külön tételnek vágott előhívó-sor visszakerül az előző tételhez
        if E and AUTO.match(clean_text(' '.join(e['lines'])).lstrip(' .,*')):
            E[-1]['lines']=E[-1]['lines']+e['lines']; E[-1]['conf']=list(E[-1]['conf'])+list(e['conf']); continue
        E.append(e)
    for e in E:
        raw,acodes=auto_fix(clean_text(' '.join(e['lines']))); raw=short_la(raw); eid=f"1929-{e['page']:04d}-{e['col']}-{e['y']:05d}"
        base=dict(id=eid,blk=eid,start_ok=e['start_ok'],page=e['page'],col=e['col'],y=e['y'],conf=round(min(e['conf'])),sorok=len(e['lines']),raw=raw)
        ms=list(PH.finditer(raw))
        if not ms:
            if re.search(r',? [l1I]\. [A-ZÁÉÍÓÖŐÚÜŰ]',raw) and len(raw)<140 and not A1.search(raw): out.append(dict(base,type='utalo')); continue
            # második menet: zajos hívószám, illetve szám nélkül is értékelhető cím
            m2=None
            for m2 in PH2.finditer(raw): pass
            body=raw[:m2.start()] if m2 else raw
            k,u,h,head=addr(body)
            if (m2 or u) and re.match(r'^[\W_]*[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]',head) and len(raw)>=28 and e['start_ok']:
                r=dict(base,type='fo',szulo='',kerulet=k,utca=u,hazszam=h,jel='',tovabbi_szam='',elohivo='')
                r['nev'],r['jelleg']=split_name(re.sub(r'^[\W_]+','',head))
                if m2: r['kozpont']=NORM.get(m2.group(1),m2.group(1)); r['szam']=re.sub(r'[^0-9-]','?',(m2.group(2)+'-'+m2.group(3)).translate(DG).replace(' ','')); r['szam_bizonytalan']='1'
                else: r['kozpont']=''; r['szam']=''; r['szam_bizonytalan']='2'
                sb=SUBURB.search(body); r['telepules']=sb.group(0).replace('Ujpest','Újpest') if sb else ('Budapest' if k else '')
                r['lakas']='1' if re.search(r'\b[Ll]ak(ása|ás|\.)',body) else '0'
                out.append(r); continue
            out.append(dict(base,type='szam_nelkul')); continue
        segs=[]; prev=0; main=''
        for i,m in enumerate(ms):
            seg=raw[prev:m.start()]
            if i>0 and not SUBK.match(seg) and not A1.search(seg) and not A2.search(seg) and not LABEL.match(seg) and not (PLACE.search(seg) and len(seg)>12): segs[-1]['tov'].append(m); prev=m.end(); continue
            segs.append(dict(text=seg,m=m,tov=[])); prev=m.end()
        for i,s in enumerate(segs):
            m=s['m']; r=dict(base); r['kozpont']=NORM.get(m.group(2),m.group(2)); r['szam']=(m.group(3)+'-'+m.group(4)).translate(DG); r['jel']=m.group(1); r['szam_bizonytalan']='1' if m.group(5) or re.search('[OolI]',m.group(3)+m.group(4)) else ''
            r['tovabbi_szam']=', '.join(x.group(0).strip() for x in s['tov'])
            r['kerulet'],r['utca'],r['hazszam'],head=addr(s['text'])
            sb=SUBURB.search(s['text']); r['telepules']=sb.group(0).replace('Ujpest','Újpest').replace('Pestujhely','Pestújhely') if sb else ('Budapest' if r['kerulet'] else ('Újpest' if r['kozpont']=='▲U' and UJP.search(s['text']) else ''))
            r['elohivo']=(re.search(r'\*\s?(\d{3}\s?-\s?\d{2})',s['text']) or [None,''])[1].replace(' ','') or (acodes[0] if acodes and r['kozpont']==AUTOKP.get(acodes[0]) else '')
            h0=re.sub(r'^[\W_]+','',head)
            if i==0 and not SUBK.match(head) and re.match(r'^[\W_]*[A-ZÁÉÍÓÖŐÚÜŰ]',head):
                r['type']='fo'; r['nev'],r['jelleg']=split_name(h0); r['szulo']=''; main=fold(r['nev'])
                lm=re.match(r'^([A-ZÁÉÍÓÖŐÚÜŰ][^:]{3,70}?)\s?[-;]?:\s*(.*)$',h0)
                if lm and len(segs)>=3 and len(lm.group(1).split())<=4 and not re.search(r'[,(]|Tele[ft]on',lm.group(1)):      # felsorolás fejléce: „Polgári fiuiskolák:”
                    r['nev']=lm.group(1).strip(' -'); r['jelleg']=lm.group(2); r['megj']='felsorolas'; main=fold(r['nev'])
            elif i>0 and r['utca'] and re.match(r'^[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]{2,}',h0) and ':' not in h0[:40] and not SUBK.match(head) and main[:3]==fold(h0)[:3] and fold(h0)>=main[:len(fold(h0))][:6]:
                r['type']='fo'; r['nev'],r['jelleg']=split_name(h0); r['szulo']=''; r['id']=eid+f"-{i}"; r['megj']='kettevalasztott'       # két előfizető egy blokkban
            else: r['type']='al'; r['nev']=''; r['jelleg']=head; r['szulo']=eid if i>0 else ''; r['id']=eid+(f"-{i}" if i>0 else '')
            r['lakas']='1' if re.search(r'\b[Ll]ak(ása|ás|\.)',s['text']) else '0'
            out.append(r)
    return link_continuations(unshort(out))
# ---------- utójavítás a teljes táblán ----------
def post(R,log=None):
    E=[r for r in R if r.get('type') in('fo','al')]
    for r in E:
        for k in ('nev_ocr','utca_ocr','kerulet_ocr','kerulet_forras'): r[k]=''
    # 1) utcanévtár a saját gyakoriságokból
    cnt=collections.Counter(r['utca'] for r in E if r['utca'])
    canon=[s for s,c in cnt.items() if c>=6]; cf={}
    for s in canon: cf.setdefault(fold(s),s) if cnt[s]<cnt.get(cf.get(fold(s),s),0) else cf.__setitem__(fold(s),s)
    keys=list(cf); fixes={}
    for s,c in cnt.items():
        if c>=6 and cf[fold(s)]==s: continue
        f=fold(s)
        if f in cf: fixes[s]=cf[f]; continue
        typ=f.rsplit('-',1)[-1]; cand=process.extractOne(f,[k for k in keys if k.rsplit('-',1)[-1]==typ and abs(len(k)-len(f))<=2],scorer=fuzz.ratio,score_cutoff=86)
        if cand and cnt[cf[cand[0]]]>=4*c: fixes[s]=cf[cand[0]]
    for r in E:
        if r['utca'] in fixes: r['utca_ocr']=r['utca']; r['utca']=fixes[r['utca']]
    # 2) keresztnév-névtár (a név 2. szava), 1 betűnyi eltérésig
    gn=collections.Counter()
    for r in E:
        t=r['nev'].split()
        if r['type']=='fo' and len(t)>=2: gn[t[1].strip(',.')]+=1
    def confus(a,b):
        if fold(a)==fold(b): return a!=b
        if len(a)!=len(b): return False
        d=[(x,y) for x,y in zip(fold(a),fold(b)) if x!=y]
        return len(d)==1 and frozenset(d[0]) in CONF
    gcan=[]
    for g,c in gn.most_common():
        if c<25: break
        if len(g)<3 or not g[0].isupper(): continue
        if any(gn[h]>=6*c and confus(h,g) for h in gcan): continue      # gyakori OCR-változat, nem önálló név
        gcan.append(g)
    gset=set(gcan)
    def fixg(w):
        core=w.strip(',.')
        suf='né' if core.endswith('né') and core[:-2] not in gset and len(core)>5 else ''
        base=core[:-2] if suf else core
        if not base or base in gset or len(base)<4 or not base[0].isupper(): return w
        if suf and base[-1] in 'áé' and (base[:-1]+{'á':'a','é':'e'}[base[-1]]) in gset: return w      # Béláné, Gézáné: szabályos nyúlás
        c=[g for g in gcan if confus(g,base)]
        return w.replace(core,c[0]+suf) if c else w
    for r in E:
        if r['type']!='fo': continue
        t=r['nev'].split()
        if len(t)>=2:
            new=[t[0]]+[fixg(w) for w in t[1:]]
            if new!=t: r['nev_ocr']=r['nev']; r['nev']=' '.join(new)
    # 4) kerület érvényessége (1929: I–X) és kitöltése az utcából
    for r in E:
        if r['kerulet'] and r['kerulet'] not in ('I','II','III','IV','V','VI','VII','VIII','IX','X'): r['kerulet']=''
    sd=collections.defaultdict(collections.Counter)
    for r in E:
        if r['utca'] and r['kerulet']: sd[r['utca']][r['kerulet']]+=1
    for r in E:
        d=sd.get(r['utca'])
        if r['kerulet']:
            r['kerulet_forras']='nyomat'
            if d and sum(d.values())>=10:
                k,c=d.most_common(1)[0]
                if k!=r['kerulet'] and c/sum(d.values())>=0.95: r['kerulet_ocr']=r['kerulet']; r['kerulet']=k; r['kerulet_forras']='utcabol_javitva'
            continue
        if d and not SUBURB.search(r['raw']):
            k,c=d.most_common(1)[0]
            if sum(d.values())>=5 and c/sum(d.values())>=0.9: r['kerulet']=k; r['kerulet_forras']='utcabol'; r['telepules']=r['telepules'] or 'Budapest'
    # 5) származtatott mezők a társadalomtörténeti elemzéshez
    ORG=re.compile(r'\b(r\.?-?t\.?|rt\.|és társa|és tsa|és fia|és fiai|testvérek|fivérek|utóda|gyár\w*|bank\w*|szövetkezet\w*|egyesület\w*|egylet\w*|hivatal\w*|minisztérium\w*|igazgatóság\w*|intézet\w*|társaság\w*|társulat\w*|vállalat\w*|iskola\w*|kórház\w*|szálló\w*|kávéház\w*|szanatórium\w*|művek|üzem\w*|kiadóhivatal\w*|szerkesztőség\w*|követség\w*|konzulátus\w*|plébánia\w*|hitközség\w*|részvénytárs\w*|ipar r)',re.I)
    for r in E:
        t=(r.get('nev') or '')+' '+(r.get('jelleg') or '')
        r['nyilv_allomas']='1' if re.search(r'Ny[ií]lv\.?\s?[áa]',r['raw']) else '0'
        mm=re.search(r'\((\d{1,2})\s?m\.\s?[áa]\.?\)',r['raw']); r['mellekallomas']=mm.group(1) if mm else ''
        r['dr']='1' if re.search(r'\bdr\b',t) else '0'
        r['no']='1' if re.search(r'(né\b|\bözv\b)',r.get('nev') or '') else '0'
        r['elofizeto_tipus']='' if r['type']=='al' else ('szervezet' if ORG.search(t) else 'szemely')
    if log is not None: log.update(utca_javitas=len(fixes),utca_alak=len(cnt),keresztnev_tar=len(gcan))
    return R
CONF={frozenset(p) for p in [('c','e'),('f','l'),('f','i'),('f','t'),('l','i'),('n','u'),('m','n'),('h','b'),('o','c'),('r','n'),('s','z'),('t','l')]}
COLS=['id','szulo','megj','page','col','type','nev','jelleg','lakas','telepules','kerulet','kerulet_forras','utca','hazszam','elofizeto_tipus','dr','no','nyilv_allomas','mellekallomas','kozpont','jel','szam','tovabbi_szam','szam_bizonytalan','elohivo','sorok','conf','nev_ocr','utca_ocr','kerulet_ocr','raw']
