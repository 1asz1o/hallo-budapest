# 031 – nem romboló összevonás: hívószám-csoportok, főtétel nélküli altételek szülőjavaslata, blokkmaradványok jelölése
import csv,collections,re,json,glob,sys,os,unicodedata
sys.path.insert(0,os.path.dirname(__file__)); import weak
SRC=os.environ.get('SRC','/mnt/user-data/outputs/AI_BP_TELEFON/04_adat_ocr/030_BPTEL_1929-05_tetelek_v25.csv')
DST=os.environ.get('DST','/mnt/user-data/outputs/AI_BP_TELEFON/04_adat_ocr/031_BPTEL_1929-05_tetelek_v26.csv')
R=list(csv.DictReader(open(SRC,encoding='utf-8-sig'),delimiter=';')); F=list(R[0].keys())
def pos(r):
    p=r['id'].split('-'); return (int(p[1]),int(p[2]),int(p[3]),p[4] if len(p)>4 else '')
def strip(s):
    s=unicodedata.normalize('NFKD',s.lower()); s=''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]','',s)
def utca_n(u):
    u=strip(u); return re.sub(r'(utca|ut|u|korut|krt|ter|rkp|rakpart|koz|sor)$','',u)
def hsz_n(h):
    m=re.match(r'\d+',h or ''); return m.group() if m else ''
def hely(r):
    t=strip(r['telepules']) if r['telepules'] and r['telepules']!='Budapest' else ''
    return '|'.join([t,r['kerulet'],utca_n(r['utca']),hsz_n(r['hazszam'])]) if r['utca'] else ''
for r in R:
    for k in ('szam_kulcs','hely_kulcs','csoport_id','csoport_meret','kanonikus_id','csoport_tipus','szulo_javaslat','szulo_javaslat_nev','szulo_modszer','jelzes'): r[k]=''
E=[r for r in R if r['type'] in('fo','al')]
# 1) hívószám-csoportok
g=collections.defaultdict(list)
for r in E:
    if r['kozpont'] and r['szam']:
        r['szam_kulcs']=f"{r['kozpont']} {r['szam']}"; r['hely_kulcs']=hely(r); g[r['szam_kulcs']].append(r)
import difflib
def sim(a,b): return difflib.SequenceMatcher(None,a,b).ratio()
def same_place(r,q):
    a=r['hely_kulcs'].split('|'); b=q['hely_kulcs'].split('|')
    if not r['hely_kulcs'] or not q['hely_kulcs']: return True
    if a[3]!=b[3] or (a[1] and b[1] and a[1]!=b[1]) or a[0]!=b[0]: return False
    return sim(a[2],b[2])>=0.75
def nkey(r): return strip(r['nev'])[:12]
cid=0; st=collections.Counter(); nv=collections.Counter()
for k,v in g.items():
    if len(v)<2: continue
    v.sort(key=pos); cl=[]
    for r in v:
        for c in cl:
            if all(same_place(r,q) for q in c): c.append(r); break
        else: cl.append([r])
    multi=len([c for c in cl if any(x['hely_kulcs'] for x in c)])>1
    for c in cl:
        cid+=1; can=next((r for r in c if r['type']=='fo'),c[0])
        names=[nkey(r) for r in c if nkey(r)]
        rel='ismetles' if len(names)>=2 and all(sim(names[0],x)>=0.7 for x in names[1:]) else ('tobb_elofizeto' if len(names)>=2 else 'fo_es_altetel')
        for r in c:
            r['csoport_id']=f'T{cid:05d}'; r['csoport_meret']=str(len(c)); r['kanonikus_id']=can['id']
            r['csoport_tipus']=('tobb_hely; ' if multi else '')+(rel if len(c)>1 else 'egyedul_ezen_a_helyen')
        st['tobb_hely' if multi else 'egy_hely']+=len(c); 
        if len(c)>1: nv[rel]+=len(c)
print('csoport-viszony',nv)
# 2) főtétel nélküli altételek: szülőjavaslat a nyomtatási sorrendben előző főtétel
order=sorted([r for r in R if r['type']=='fo' and not r['szulo']],key=pos)
import bisect; keys=[pos(r) for r in order]
HINT=[('Államvasut',r'^Államvasutak'),('Müegyetem',r'^(Műegyetem|Müegyetem) Kir'),('Műegyetem',r'^(Műegyetem|Müegyetem) Kir'),
 ('egyetemi',r'^Egyetem'),('székesfőváros',r'^Budapest székesfőváros$'),('posta',r'^Posta(vezérig|igazg)'),('Ujpest',r'^Ujpest'),
 ('rendőr',r'^Rendőrség'),('vásárcsarnok',r'^Vásárcsarnok'),('Pestvármegyei',r'^Pestvármegyei hivatalok'),('iskolák',r'^(Iskol|Községi)'),
 ('Plébánia',r'Plébán'),('Gázmüvek',r'^Gázm')]
orph=[r for r in R if r['type']=='al' and not r['szulo'] and 'eleje nem látszik' in r['megj_lm']]
mst=collections.Counter()
for r in orph:
    i=bisect.bisect_left(keys,pos(r))-1
    if i<0: continue
    h=re.search(r'\(([^)]*)\)',r['megj_lm']); hint=h.group(1) if h else ''
    pat=next((pt for k,pt in HINT if k.lower() in hint.lower()),None)
    p=None
    if pat:
        for j in range(i,-1,-1):
            q=order[j]
            if keys[i][0]-keys[j][0]>8: break
            if re.search(pat,q['nev']): p=q; break
        if p: r['szulo_modszer']='utalas_szerinti_intezmeny ('+hint+')'
    if p is None:
        p=order[i]; same=keys[i][:2]==pos(r)[:2]
        r['szulo_modszer']=('elozo_fotetel_azonos_hasab' if same else 'elozo_fotetel_elozo_hasab')+('; utalas nem talalt: '+hint if hint else '')
    r['szulo_javaslat']=p['id']; r['szulo_javaslat_nev']=p['nev']
    mst[r['szulo_modszer'].split(' (')[0].split(';')[0]]+=1
# 3) látott blokkmaradványok
seen=set()
for f in glob.glob('/home/claude/work/vis/m*.json'): seen|=set(json.load(open(f)))
bm=0
for r in R:
    if r['forras']=='ocr' and r['type']=='szam_nelkul' and weak.reason(r)=='blokk':
        r['jelzes']='blokk_maradvany_latott' if r['id'] in seen else 'blokk_maradvany'; bm+=1
w=csv.DictWriter(open(DST,'w',encoding='utf-8-sig',newline=''),fieldnames=list(R[0].keys()),delimiter=';'); w.writeheader(); w.writerows(R)
print('sorok',len(R),'csoportok',cid,st,'arva altetel',len(orph),mst,'blokk',bm,collections.Counter(r['jelzes'] for r in R if r['jelzes']))
