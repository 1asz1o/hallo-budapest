# N031d – név nélküli térképi pöttyök: a nyers OCR-blokkok sorrendjéből a név visszaállítása
import pandas as pd, re, json, unicodedata
O='/mnt/user-data/uploads/AI_BP_TELEFON/04_adat_ocr/'
NYERS={1936:[('1936/077_tetelek_1936.csv',None)],
       1945:[('1945/196_tetelek_1945-10.csv','1945-10'),('1945/196_tetelek_1945-10_potfuzet.csv','1945-10p')],
       1946:[('1945/196_tetelek_1945-10.csv','1945-10'),('1945/196_tetelek_1945-10_potfuzet.csv','1945-10p'),('1946/196_tetelek_1946-01_potfuzet.csv','1946-01p')],
       1947:[('1947/196_tetelek_1947.csv',None)],1948:[('1948/077_tetelek_1948.csv',None)],
       1949:[('1949/077_tetelek_1949.csv',None)],1950:[('1950/077_tetelek_1950.csv',None)]}
R=pd.read_pickle('pontok/parositas_nyers.pkl')
UJ=pd.read_pickle('pontok/mozgatas_elo.pkl'); UJID=set()
GF={1936:'077_BPTEL_1936',1945:'196_BPTEL_1945',1946:'196_BPTEL_1946',1947:'196_BPTEL_1947',1948:'077_BPTEL_1948',1949:'077_BPTEL_1949',1950:'077_BPTEL_1950'}
fold=lambda s: unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode()
TEL=re.compile(r'\d[\d ]*-\s?\d{2,3}(?:-\d{2})?')

def nyers(ev):
    L=[]
    for f,r in NYERS[ev]:
        t=pd.read_csv(O+f,sep=';',dtype=str,encoding='utf-8-sig'); t['resz']=r if r else ''
        L.append(t)
    t=pd.concat(L,ignore_index=True)
    for c in ['page','col','y']: t[c+'_n']=pd.to_numeric(t[c],errors='coerce')
    t['blokk']=t.id.str.replace(r'-\d+$','',regex=True).where(t.id.str.count('-')>=4,t.id)
    return t

def farok(raw, szamok):
    """a blokk szövegéből az utolsó hívószám utáni rész"""
    raw=raw or ''
    pos=-1
    for s in szamok:
        if not s: continue
        p=raw.rfind(s)
        if p>=0: pos=max(pos,p+len(s))
    if pos<0:
        ms=list(TEL.finditer(raw))
        if not ms: return None
        pos=ms[-1].end()
    return raw[pos:].strip(' .,:;—-_|')

KER=re.compile(r',?\s*\b([IVX]{1,5})\.?\s*$')
eredm=[]
for ev in NYERS:
    t=nyers(ev); m=R[ev]
    ures=m.nev.fillna('').str.strip().str.len()<2
    rz=m['resz'].fillna('') if 'resz' in m else pd.Series('',index=m.index)
    kulcs=set(zip(rz[ures],m.loc[ures,'id_g']))
    # az új (eddig térkép nélküli, most helyet kapott) név nélküli tételek is
    _j,_uj=UJ[ev]; _n=_uj[_uj.nev_a.fillna('').astype(str).str.strip().str.len()<2]
    _g=pd.read_csv(f'/home/claude/N016/geo_v2/{GF[ev]}_geokodolt_N016.csv',sep=';',dtype=str,usecols=lambda c:c in ('id','resz'))
    _rm=dict(zip(_g.id,_g.resz.fillna(''))) if 'resz' in _g else {}
    UJID.update((ev,i) for i in _n.id)
    kulcs|=set((_rm.get(i,''),i) for i in _n.id)
    t['np']=[(r,i) in kulcs for r,i in zip(t.resz,t.id)]
    # blokkok olvasási sorrendben, részenként
    B=t.groupby(['resz','blokk'],sort=False).agg(page=('page_n','first'),col=('col_n','first'),y=('y_n','first'),
        raw=('raw','first'),tipusok=('type',lambda x:'|'.join(x)),szamok=('szam',lambda x:list(x.fillna(''))),
        nevek=('nev',lambda x:[v for v in x if isinstance(v,str) and v.strip()])).reset_index()
    B=B.sort_values(['resz','page','col','y']).reset_index(drop=True)
    B['sorsz']=B.index
    pos={(r,b):i for i,(r,b) in enumerate(zip(B.resz,B.blokk))}
    for _,r in t[t.np].iterrows():
        resz_=r.id.rsplit('-',1)[1] if r.id.count('-')>=4 else '0'
        kat=f"{r.type}_{'0' if resz_=='0' else '>0'}"
        i=pos[(r.resz,r.blokk)]
        elozo=B.loc[i-1] if i>0 and B.loc[i-1,'resz']==r.resz else None
        # alfabetikus szomszédok: az előző és a következő ismert név
        P=[n for j in range(i-1,max(-1,i-40),-1) if B.loc[j,'resz']==r.resz for n in reversed(B.loc[j,'nevek'])][:12]
        N=[n for j in range(i,min(len(B),i+40)) if B.loc[j,'resz']==r.resz for n in B.loc[j,'nevek']][:12]
        fk=None; forras=''
        if kat=='al_0' and elozo is not None:
            if 'szam_nelkul' in elozo.tipusok and not any(elozo.szamok):
                fk=(elozo.raw or '').strip(' .,:;—-_|'); forras='előző sor (szám nélküli névsor)'
            else:
                fk=farok(elozo.raw,elozo.szamok); forras='előző blokk vége'
        eredm.append(dict(ev=ev,resz=r.resz,id=r.id,kat=kat,uj_pont=(ev,r.id) in UJID,kerulet=r.kerulet,utca=r.utca,hazszam=r.hazszam,szam=r.szam,
                          raw=r.raw,elozo_blokk=None if elozo is None else elozo.blokk,elozo_raw=None if elozo is None else elozo.raw,
                          farok=fk,forras=forras,P=P,N=N))
E=pd.DataFrame(eredm)
E.to_pickle('pontok/nevtelen_jeloltek.pkl')
print(E.groupby(['ev','kat']).size().unstack(fill_value=0))
print(E[E.kat=='al_0'].farok.isna().groupby(E.ev).sum())
