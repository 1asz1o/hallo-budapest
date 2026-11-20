import csv,json,glob,re,collections,unicodedata,sys,os
import parse4
SRC='/home/claude/work/full/1929_v45_base.csv'
DST=os.environ.get('DST','/mnt/user-data/outputs/AI_BP_TELEFON/04_adat_ocr/028_BPTEL_1929-05_tetelek_v23.csv')
R=list(csv.DictReader(open(SRC,encoding='utf-8-sig'),delimiter=';')); byid={r['id']:r for r in R}
for r in R: r['forras']='ocr'; r['megj_lm']=''
def nz(s): return re.sub(r'[\s.,]','',s or '').lower()
def na(s): return ''.join(c for c in unicodedata.normalize('NFD',nz(s)) if unicodedata.category(c)!='Mn')
st=collections.Counter(); ch=collections.Counter(); new=[]; drop=collections.Counter(); vsz=collections.defaultdict(set); log=[]
for f in sorted(glob.glob('/home/claude/work/vis/tr/'+os.environ.get('GL','m*')+'.txt')):
    ids=json.load(open(f.replace('/tr/','/').replace('.txt','.json')))
    for ln in open(f,encoding='utf-8'):
        p=ln.rstrip('\n').split('|')
        if len(p)<10: continue
        idx,T,nev,tel,ker,utca,hsz,kp,szam,megj=p[:10]; m=re.match(r'(\d+)([a-z]?)',idx); eid=ids[int(m.group(1))-1]; suf=m.group(2)
        if eid not in byid: st['megszunt_id_'+T]+=1; continue
        r=byid[eid]
        if r.get('megj')=='kettevalasztott' and eid.rsplit('-',1)[0] in byid:      # kettéválasztott sor: a kivágás a blokk elejét mutatja
            eid=eid.rsplit('-',1)[0]; r=byid[eid]; st['blokkfore_iranyitva']+=1
        st['lap_sor']+=1
        if T=='x': r['megj_lm']=megj; r['forras']='latasmodell_nem_tetel' if megj in('hirdetés','nem tétel','utaló') else r['forras']; st['x_'+megj.split(',')[0]]+=1; continue
        vals=dict(nev=nev,kerulet=ker,utca=utca,hazszam=hsz,kozpont=kp,szam=szam,telepules=tel.replace('Ujpest','Újpest') if tel else ('Budapest' if ker else ''))
        if suf and T in('a','f'):                       # altétel vagy a blokkban rejtőző külön főtétel
            n=dict(r); n.update(vals); n['id']=eid+'-v'+suf; n['type']='al' if T=='a' else 'fo'; n['szulo']=eid if T=='a' else ''
            n['nev']=nev if T=='f' else ''; n['jelleg']=nev if T=='a' else ''; n['forras']='latasmodell'; n['megj_lm']=megj; n['szam_bizonytalan']=''; n['kerulet_forras']='nyomat' if ker else ''
            for k in ('nev_ocr','utca_ocr','kerulet_ocr','tovabbi_szam','elohivo'): n[k]=''
            n['lakas']='1' if re.search(r'[Ll]ak',nev) else '0'; new.append(n); st['uj_'+n['type']]+=1
            drop[eid]+=(T=='a'); vsz[eid].add((kp,szam))       # a kivágásban látott sorok az első ugyanennyi OCR-altétel helyére lépnek
            continue
        was=r['type']; st['volt_'+was]+=1
        if T=='p':
            for k in ('nev','kerulet','utca','hazszam'):
                if vals[k] and na(vals[k])!=na(r.get(k,'')): ch['p_'+k]+=1; r[k]=vals[k]
            if vals['telepules'] and not r.get('telepules'): r['telepules']=vals['telepules']
            r['forras']='latasmodell_reszleges'; r['megj_lm']=megj
            if was=='szam_nelkul': r['type']='fo'; r['szam_bizonytalan']='2'; r['szulo']=''
            st['reszleges']+=1; continue
        tgt='al' if T=='a' else 'fo'
        if was in('fo','al'):
            for k,strict in (('szam',1),('kozpont',1),('nev',0),('kerulet',1),('utca',0),('hazszam',1)):
                if T=='a' and k=='nev': continue
                old=r.get(k,''); 
                if nz(old)!=nz(vals[k]): ch[k]+=1; ch[k+'_ekezeten_tul']+= (na(old)!=na(vals[k])); log.append((eid,k,old,vals[k]))
            st['javitott_tetel']+= any(nz(r.get(k,''))!=nz(vals[k]) for k in ('szam','kozpont','kerulet','utca','hazszam')+(()if T=='a' else('nev',)))
        else: st['blokkbol_tetel']+=1
        if T=='a': r['jelleg']=nev; r['nev']=''
        else: r['nev']=nev
        for k in ('kerulet','utca','hazszam','kozpont','szam','telepules'): r[k]=vals[k]
        r['type']=tgt; r['forras']='latasmodell'; r['megj_lm']=megj; r['szam_bizonytalan']=''; r['kerulet_forras']='nyomat' if ker else ''
        if megj.startswith('további:'): r['tovabbi_szam']=megj[9:]
        st['atirt']+=1
nd={}
for n in new: nd[n['id']]=n                      # ugyanazt a blokkot többször is olvashattam: az utolsó olvasat marad
print('ismetelt betujeles sor:',len(new)-len(nd)); new=list(nd.values())
subs=collections.defaultdict(list); dup=set()
for r in R:
    if r.get('szulo') in drop and r['forras']=='ocr' and r['id'].startswith(r['szulo']+'-'): subs[r['szulo']].append(r)
    if r.get('megj')=='kettevalasztott' and r['forras']=='ocr' and (r['kozpont'],r['szam']) in vsz.get(r['id'].rsplit('-',1)[0],()): dup.add(r['id'])
kill=set()
for e,L in subs.items():
    L.sort(key=lambda r:int(r['id'].rsplit('-',1)[1]))
    for i,r in enumerate(L):
        if i<drop[e] or (r['kozpont'],r['szam']) in vsz[e]: kill.add(r['id'])    # a kivágáson túli (nem látott) altételek megmaradnak
out=[r for r in R if r['id'] not in kill and r['id'] not in dup]+new; print('kettos kettevalasztott sor torolve:',len(dup))
out.sort(key=lambda r:r['id'])
cols=parse4.COLS+['forras','megj_lm']
w=csv.DictWriter(open(DST,'w',newline='',encoding='utf-8-sig'),cols,delimiter=';',extrasaction='ignore',restval=''); w.writeheader(); w.writerows(out)
print(dict(st)); print(dict(ch)); print('eldobott OCR-altétel:',len(R)+len(new)-len(out),'sor:',len(out))
json.dump(log,open('/home/claude/work/vis/changes.json','w'),ensure_ascii=False)
E=[r for r in out if r['type'] in('fo','al')]; print('tetel',len(E),'teljes cim',sum(bool(r['kerulet'] and r['utca'] and r['hazszam']) for r in E),'forras',collections.Counter(r['forras'] for r in out))
