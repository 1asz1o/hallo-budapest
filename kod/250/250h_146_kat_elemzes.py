# 250 – a 146-os gyűjtőcsoport-elemzés változatlan logikával, paraméterezett adatkönyvtárral (Módszer fül táblázata)
# 146 – a „Magánszemélyek és egyéb” (19), a „Besorolatlan” (20) és a szaknévsoron kívüli (-1) tételek foglalkozás-elemzése
import json, re, collections, sys, unicodedata, importlib.util
D=sys.argv[1].rstrip('/')+'/'; KI=sys.argv[2]
src=open('/mnt/user-data/uploads/AI_BP_TELEFON/03_kod/069_agazat_1906.py').read().split('T = json.load')[0].replace('/home/claude/work/site/data/',D)
ns={}; exec(src,ns)
SZOTAR=ns['SZOTAR']; fold=ns['fold']; A=ns['A']; AG=ns['AG']
STAT=[('magánzó',r'maganzo|maganz'),('özvegy',r'\bozv'),('nyugalmazott',r'\bnyug|nyugd'),('háztulajdonos / földbirtokos',r'haztulaj|hazbirt|foldbirt|birtokos'),('lakás',r'lakas|nyaralo|villa\b'),('tisztviselő / alkalmazott',r'tisztv|hivatalnok|titkar|igazgato|cegvezeto|fonok|ellenor|penztar|konyvelo|alkalmazott|tisztviselo'),('katona / honvéd',r'ezredes|alezred|ornagy|szazados|tabornok|honved|hadnagy|tengernagy'),('nemesi / udvari cím',r'\bgrof|\bbaro|\bherceg|lovag|kamarás|udvari|v\.\s*b\.\s*t|titkos tan|orsz.*kepv|kepviselo')]
STAT=[(n,re.compile(p)) for n,p in STAT]
def ok(fogl):
    f=fold(fogl)
    for a,rx in SZOTAR:
        m=rx.search(f)
        if m: return AG[a]
    return None
def stat(fogl):
    f=fold(fogl)
    for n,rx in STAT:
        if rx.search(f): return n
    return None
out={}
for ev in [1906,1917,1929,1936,1948,1949,1950]:
    d=json.load(open(D+f'elofizetok_{ev}.json')); T=d['tetelek']; ag=d['agazatok']
    R={}
    for g in [19,20,-1]:
        S=[t for t in T if t[6]==g]
        c_ag=collections.Counter(); c_st=collections.Counter(); c_f=collections.Counter(); pel=collections.defaultdict(list); multi=0
        for t in S:
            fogl=((t[3] or '') if ev==1929 else re.sub(r'^\s*\S+\s+\S+','',t[2] or '',count=1)).strip()
            a=ok(fogl); s=stat(fogl) if not a else None
            key=a or s or ('üres' if not fogl else 'egyéb / nem azonosított')
            (c_ag if a else c_st)[key]+=1
            w=re.sub(r'\(.*?\)','',fogl).strip(' .,')[:40]
            if w: c_f[w.lower()]+=1
            if len(pel[key])<6 and fogl: pel[key].append(fogl[:50])
            if g==19 and t[7] and '|' in t[7]: multi+=1
        R[g]=dict(n=len(S),agazat=c_ag.most_common(),statusz=c_st.most_common(),fogl=c_f.most_common(40),pelda=dict(pel),tobb_rovat=multi)
    out[ev]=dict(N=len(T),R=R)
json.dump(out,open(KI,'w'),ensure_ascii=False,indent=1)
for ev,o in out.items():
    for g in [19,20,-1]:
        r=o['R'][g]
        if not r['n']: continue
        tot_ag=sum(v for k,v in r['agazat'])
        print(ev,g,r['n'],'→ ágazatba sorolható:',tot_ag,f"({100*tot_ag/r['n']:.0f}%)",'több rovat:',r['tobb_rovat'])
        print('   ', r['agazat'][:8]); print('   ', r['statusz'][:8])
