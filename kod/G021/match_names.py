import json,re,collections
from load_pb import strip
pb=json.load(open('pb.json'))
def tok(s): return re.findall(r"[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]+(?:-[A-ZÁÉÍÓÖŐÚÜŰ]?[a-záéíóöőúüű]+)?",s)
def n(s): return s.lower()
SKIP={'dr','ifj','id','özv','kir','cs','és','társa','társ','a','az'}
# given names: 2nd token of personal entries, frequent
c=collections.Counter()
for r in pb:
    t=[n(x) for x in tok(r['nev'] or '')]
    if len(t)>=2: c[t[1]]+=1
GIV={g for g,k in c.items() if k>=40 and len(g)>2 and not g.endswith('ne')}
BAD={'beruházási','bizottság','bolt','budapest','budapesti','dolgozók','egyesült','egyesülés','első','finommechanikai','fischer','gazdasági','gyár','gyárépítési','gépgyár','hirdető','hivatal','hona','horváth','igazgatóság','intézet','ipari','iroda','kereskedelmi','kisipari','kispest','kiss','klein','kovács','központ','központi','központja','külflorgalmi','lakása','lakásépítési','lapja','lukács','magyar','minisztérium','műszaki','művek','nagy','nagykereskedelmi','nemzeti','nyomda','országos','pesti','sport','stern','szabó','szakosztály','szent','szerelő','székely','testvérek','textilművek','tsa','társa','társai','ujpest','vajda','vállalat','városi','vörös','weisz','állami','általános','újpest','kávéház','követség'}
GIV-=BAD
GIV|={'albert','jeno','imre','miksa','gedeon','mor','zsigmond','lipot'}
def is_giv(t): return t in GIV or (t.endswith('ne') and t[:-2] in GIV)
NOT_SUR={'budapest','magyar','szent','szűz','király','utca','tér','balra','jobbra','szemben','középen','előtte','mögötte','háttérben','előtérben','a','az','boldog'}
AFTER=re.compile(r'^\s*\)?\s*-?\s*(?:\([^)]{0,45}\)\s*)?(?:[A-ZÁÉÍÓÖŐÚÜŰ][\wáéíóöőúüű\-]*\s+){0,2}(?:utca|út|útja|tér|tere|téri|körút|rakpart|park|liget|sétány|fasor|köz|híd|gimnázium|iskola|egyetem|tudományegyetem|főiskola|templom|kórház|szobra|szobor|emlékmű|emléktábla|sír|síremlék|mauzóleum|uszoda|sportuszoda|stadion|színház|intézet|kollégium|gyógyszertár|laktanya|telep|lakótelep|általános|művelődési|emlékház|múzeum|díj|-díj|-díjas|nevét|nevű|nevével|sportuszod|uszod|iskol|egyetem|templom|kórház|színház|gimnáz|kollég|pályaudvar|szanatórium|telep|ház\b|lakótelep|téri|körtér|sétány|bástyasétány|rondella|tanulóotthon|otthon\b)',re.I)
def pb_key(nev):
    t=[n(x) for x in tok(nev or '')]
    t=[x for x in t if x not in SKIP]
    if len(t)>=2 and is_giv(t[1]) and not is_giv(t[0]): return t[0]+' '+t[1]
idx=collections.defaultdict(list)
for i,r in enumerate(pb):
    k=pb_key(r['nev'])
    if k: idx[k].append(i)
OCC=['orvos','ugyved','festo','szobrasz','mernok','epitesz','szinesz','szinmuvesz','tanar','keresked','gyaros','fenykepesz','szabo','cukrasz','vendeglos','etterem','kavehaz','bankar','nyomda','konyvkeresked','zeneszerzo','enekes','enekm',' iro','ujsagiro','szerkeszto','gyogyszeresz','fogorvos','asztalos','lakatos','villanyszerel','szallodas','hentes','pek','fodrasz','ekszeresz','orasmester','optikus','kiado','professzor','egyetemi tanar','miniszter','kepviselo','polgarmester','tabornok','ezredes','szanatorium','klinika','part','miniszterelnok','biboros','puspok','olimpiai','bajnok','vizilabd','uszo','labdarug','pilota','repulo','katona','honved','szocialista','kommunista','kelmefest','bizomanyos','vendeglos']
def occn(s): return ' '+strip(s).lower()
def occ(s,drop=''):
    s=occn(s)
    if drop: s=s.replace(strip(drop).lower(),' ')
    return {o.strip() for o in OCC if re.search(r'\b'+re.escape(o.strip())+('' if len(o.strip())>4 else r'\b'),s)}
addr=collections.defaultdict(set)
for l in json.load(open('links_addr_clean.json')): addr[l['mid']].add(l['pb_id'])
recs=[json.loads(l) for l in open('fortepan_hu.jsonl')]
out=[]
for r in recs:
    d=(r.get('description') or [''])[0]
    if not d: continue
    yr=(r.get('year') or [None])[0]; mid=r['mid'][0]
    T=tok(d); N=[n(x) for x in T]
    seen=set()
    for i in range(len(T)-1):
        s,g=N[i],N[i+1]
        if s in NOT_SUR or is_giv(s) or not is_giv(g): continue
        k=s+' '+g
        if k in seen or k not in idx: continue
        mm=re.search(re.escape(T[i])+r'\s+'+re.escape(T[i+1]),d)
        if mm and AFTER.match(d[mm.end():mm.end()+40]): continue
        if mm and re.search(r'(?i)gimn|iskol|zászlóalj|kollég|szanatór|intézet|otthon|egyesület|díj',d[mm.end():mm.end()+45]): continue
        seen.add(k)
        ents=[pb[j] for j in idx[k]]
        vols=sorted({e['vol'] for e in ents})
        per_vol=max(collections.Counter(e['vol'] for e in ents).values())
        yok = yr is None or (vols[0]-25<=yr<=vols[-1]+12)
        m=re.search(re.escape(T[i])+r'\s+'+re.escape(T[i+1])+r'[^.;]{0,90}',d); ctx=m.group(0) if m else ''
        o_fp=occ(ctx,T[i]+' '+T[i+1])
        o_hit=sorted(set().union(*[occ(e['full'],T[i]+' '+T[i+1]) for e in ents])&o_fp)
        a_hit=any(e['id'] in addr.get(mid,()) for e in ents)
        o_pb=set().union(*[occ(e['full'],T[i]+' '+T[i+1]) for e in ents])
        conflict=bool(o_fp) and bool(o_pb) and not (o_fp&o_pb)
        tier='A' if (yok and (a_hit or (o_hit and per_vol<=3))) else ('B' if (yok and per_vol==1 and not conflict) else 'C')
        out.append(dict(mid=mid,year=yr,place=', '.join(r.get('varos_name') or []),name=T[i]+' '+T[i+1],key=k,tier=tier,
            same_address=a_hit,shared_occupation=';'.join(o_hit),entries_per_volume=per_vol,volumes=' '.join(map(str,vols)),
            context=ctx[:140],pb_examples=' || '.join(sorted({e['full'][:90] for e in ents})[:3])))
json.dump(out,open('links_names.json','w'),ensure_ascii=False)
print(len(GIV),'given names;',len(out),'name links')
print(collections.Counter(o['tier'] for o in out))
print(len({o['mid'] for o in out if o['tier'] in 'AB'}),'photos in tiers A/B;',len({o['key'] for o in out if o['tier'] in 'AB'}),'names')
