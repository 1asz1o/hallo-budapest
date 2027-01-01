# N031r – a visszaállított nevek véglegesítése
#  1936–1950 és 1929 (szülő nélküli, kétsoros tételek): a jelölt név (az előző OCR-blokk vége, ill. a fölötte álló sor) akkor fogadható el, ha
#   (a) a lapkép újraolvasásában a hívószámhoz tartozó tétel ELSŐ SORA (függő behúzás szerint, a hasábközök alapján kijelölt hasábban)
#       ugyanazzal a szóval kezdődik, mint a jelölt (csonka kezdőbetű esetén a lapképről pótolva), és a jelölt első szavai közül
#       legalább kettő a tétel szövegében is megvan; vagy
#   (b) nincs lapkép-olvasat, de egy másik kötetben ugyanazon a hívószámon álló név ugyanazzal a szóval kezdődik, és a jelölt névszerű.
#  1929 (szülőtételhez kötött sorok): N031o szabálya.
import pandas as pd, re, os, glob, json, unicodedata
exec(open('N031l_megerosites.py').read())
_s=open('N031e_nevjavaslat.py').read(); exec(_s[_s.index('ROM='):_s.index("E['P']=")])
def ncol(ev,resz): return 3 if ev==1929 else 2 if resz in ('1945-10','1945-10p') else 4
def zaro_tisztit(s):
    if not s: return s
    s=re.sub(r',?\s*\[[^\]]{0,12}$','',s)
    s=re.sub(r',\s*[IVXLU1l]{1,5}\b\.?.{0,25}$','',s)
    s=re.sub(r',\s*(?!Rt|Kft|Bt|Kkt)[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]{0,4}\.?$','',s)   # a cím csonka eleje („, Bost”)
    s=re.sub(r'[\s,;:!|/\[\]\-—_]+$','',s)
    return s.strip()
def elso_szo(s):
    m=re.findall(r'[^\W\d_]{2,}',re.sub(r'^\W*(?:\b\w\b\W*){0,2}','',s or ''))
    return m[0] if m else ''
def _kozos_veg(a,b):
    n=0
    while n<min(len(a),len(b)) and a[-1-n]==b[-1-n]: n+=1
    return n
def kezdet_ellenor(c,elso_sor):
    """(javított név | None, megjegyzés): a jelölt első szava a tétel első sorának első szava-e; a csonka/hibás kezdetet a lapképről javítja"""
    F=elso_szo(elso_sor); W=jelentos(c)
    if not F or not W: return None,''
    for i in (0,1):
        if i>=len(W): break
        tok=W[i]; ft,fF=fold(tok),fold(F)
        if len(ft)<3: continue
        k=_kozos_veg(ft,fF)
        if hasonlo(tok,F)>=0.75 or (k>=len(ft)-2 and k>=3 and len(fF)-len(ft)<=4):
            ujtok=tok
            if tok[0].islower() and F[0].isupper() and not (k>=len(ft)-2 and k>=3):
                j=next((j for j in (1,2) if len(fF)>j and fF[j:j+3]==ft[:3]),None)
                if j: ujtok=F[:j].replace('Ä','Á')+tok
            elif F[0].isupper() and k>=len(ft)-2 and k>=3 and fF[:len(fF)-k]!=ft[:len(ft)-k]:
                pre=F[:len(F)-k].replace('ä','á').replace('Ä','Á')
                ujtok=pre+tok[len(tok)-k:]
            uj=ujtok+c[c.find(tok)+len(tok):]
            megj=('a jelölt eleji szemét elhagyva; ' if i else '')+(f'első szó a lapképről javítva ({tok} → {ujtok})' if ujtok!=tok else '')
            return uj,megj.strip('; ')
    return None,''
def szoegyezes(c,szoveg):
    L=lapszavak(szoveg); W=jelentos(c)[:3]
    return sum(1 for w in W if any(hasonlo(w,x)>=0.7 for x in L)),len(W)
# évközi: ugyanazon a hívószámon más kötetben álló nevek első szava
A=pd.read_pickle('/home/claude/N016/out_a.pkl'); A=A[A.ev>=1936]
A['d']=A.tel.fillna('').astype(str).str.replace(r'\D','',regex=True)
EK={}
for ev,d,n in zip(A.ev,A.d,A.nev.fillna('').astype(str)):
    if len(d)>=5 and n.strip(): EK.setdefault(d,[]).append((ev,elso_szo(n)))
UTONEV={fold(x) for x in 'László János József István Ferenc Gyula Lajos Sándor Béla Károly Imre Mihály Antal Ernő Jenő Géza Zoltán Pál Dezső Miklós Endre Andor Ödön Tibor Emil Rezső György Gábor Árpád Kálmán Lipót Vilmos Henrik Ignác Mór Adolf Samu Elemér Aladár Albert Artúr Arnold Ármin Bertalan Dénes Ede Frigyes Gusztáv Győző Hugó Iván Jakab Jónás Kornél Lénárd Márton Mátyás Nándor Oszkár Pál Péter Richárd Róbert Rudolf Sámuel Simon Tamás Tivadar Viktor Vince Zsigmond Mária Erzsébet Ilona Margit Anna Irén Julia Katalin Rózsa Teréz Gizella Olga Ida Klára Etelka Jolán Malvin Paula Sarolta Vilma'.split()}
def evkozi_elso(ev,szam,c):
    w0=jelentos(c)
    if w0 and fold(w0[0]) in UTONEV: return False      # a jelölt keresztnévvel kezdődik: a vezetéknév elveszhetett
    d=re.sub(r'\D','',szam if isinstance(szam,str) else ''); w=jelentos(c)
    if not w: return False
    return any(e!=ev and x and hasonlo(w[0],x)>=0.8 for e,x in EK.get(d,[]))
rows=[]
def feldolgoz(ev,nyers_id,resz,kat,uj,szam,c,P=None,N=None):
    p=nyers_id.split('-'); page,col=int(p[1]),int(p[2]); yy=int(re.sub(r'\D','',p[3]) or 0)
    k=nyers_id[:4]; rz=resz if k in ('1945','1946') else ''
    e,st=tetel_eleje3(k,rz,page,col,ncol(ev,resz),szam,yy if ev!=1929 else None)
    d=dict(ev=ev,nyers_id=nyers_id,resz=resz,kat=kat,uj_pont=uj,szam=szam,jelolt=c,lap_allapot=st,
           elso_sor=(e or {}).get('elso_sor'),lapszoveg=(e or {}).get('szoveg'),nev=None,modszer=None,megj='')
    if not c: rows.append(d); return
    c=zaro_tisztit(c)
    if re.search(r'\d{1,3}\s?[-—]\s?\d{2,3}',c) or re.search(r'[-–](?:u|út|utca|tér|krt|sor)\.?\s*\d',c):
        d.update(megj='a jelöltben hívószám vagy cím áll (két tétel összefolyt)'); rows.append(d); return
    if st=='ok' and e.get('elso_sor'):
        c2,megj=kezdet_ellenor(c,e['elso_sor'])
        if c2 and not nevszeru(c2):
            d.update(megj='a jelölt nem névszerű (cím vagy listasor)'); rows.append(d); return
        if c2:
            Wc=jelentos(c2); Fs=[w for w in re.findall(r'[^\W\d_]{2,}',re.sub(r'^\W*(?:\b\w\b\W*){0,2}','',e['elso_sor'])) if fold(w) not in STOPM]
            if len(Wc)>=2 and len(Fs)>=2:
                a2,b2=fold(Wc[1]),fold(Fs[1])
                if a2.endswith('ne')!=b2.endswith('ne') and hasonlo(a2,b2)<0.95:
                    d.update(megj='a második szó (keresztnév, „-né”) eltér a lapképtől'); rows.append(d); return
            n,m=szoegyezes(c2,e['szoveg'])
            if n>=2 or (m==1 and n==1 and len(jelentos(c2)[0])>=6):
                d.update(nev=zaro_tisztit(c2),modszer='lapkép: a tétel első sora és szövege egyezik',megj=megj); rows.append(d); return
        d.update(megj='lapképpel nem egyezik')
    elif st!='ok' and nevszeru(c) and evkozi_elso(ev,szam,c):
        d.update(nev=c,modszer='más kötetben ugyanazon a hívószámon ugyanaz a név',megj='lapkép-olvasat nélkül')
    rows.append(d)
E=pd.read_pickle('pontok/nevtelen_jeloltek3.pkl')
E=E[E.kat.isin(['al_0','fo_0','folytatas_0'])]
for _,r in E.iterrows():
    c=r.jelolt if isinstance(r.jelolt,str) and r.jelolt else (tisztit(r.farok) if isinstance(r.farok,str) else None)
    feldolgoz(r.ev,r.id,r.resz,r.kat,bool(r.uj_pont),r.szam,c)
E2=pd.read_pickle('pontok/nevtelen_jeloltek3.pkl')
for _,r in E2[E2.kat=='al_>0'].iterrows():
    rows.append(dict(ev=r.ev,nyers_id=r.id,resz=r.resz,kat=r.kat,uj_pont=bool(r.uj_pont),szam=r.szam,nev=None,modszer=None,megj='lista tétele a blokk közepén; a fejléc nem azonosítható'))
X=pd.read_pickle('pontok/nevtelen_1929_dontes.pkl')
for _,r in X.iterrows():
    if r.kat=='1929_szulo':
        d=dict(ev=1929,nyers_id=r.id,resz='',kat=r.kat,uj_pont=bool(r.uj_pont),szam=r.szam,nev=None,modszer=None,jelleg=r.jelleg_sajat if isinstance(r.jelleg_sajat,str) else '')
        if isinstance(r.dontes,dict): d.update(nev=r.dontes['nev'],jelleg=r.dontes['jelleg'],modszer=r.dontes['modszer'])
        rows.append(d)
    elif r.kat=='1929_elozo_sor':
        feldolgoz(1929,r.id,'',r.kat,bool(r.uj_pont),r.szam,tisztit(r.farok) if isinstance(r.farok,str) else None)
        rows[-1]['jelleg']=r.jelleg_sajat if isinstance(r.jelleg_sajat,str) else ''
    else:
        rows.append(dict(ev=1929,nyers_id=r.id,resz='',kat=r.kat,uj_pont=bool(r.uj_pont),szam=r.szam,nev=None,modszer=None))
Nn=pd.DataFrame(rows)
Nn.to_pickle('pontok/nevek_osszes.pkl')
ok=Nn[Nn.modszer.notna()].copy(); ok['jelleg']=ok.get('jelleg',pd.Series('',index=ok.index)).fillna('')
ok[['ev','nyers_id','nev','jelleg','modszer']].to_pickle('pontok/nevek_vegleges.pkl')
print(Nn.groupby(['ev','kat']).apply(lambda g: pd.Series({'n':len(g),'lapkep_ok':(g.get('lap_allapot')=='ok').sum(),'elfogadva':g.modszer.notna().sum()})).to_string())
print('összesen',len(Nn),'elfogadva',len(ok)); print(ok.modszer.str[:25].value_counts().to_dict())
