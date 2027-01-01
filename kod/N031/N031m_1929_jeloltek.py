# N031m – 1929: a név nélküli pöttyök nevének jelöltjei
#  (a) szülőtétel (a feldolgozás során megállapított főtétel), ha közvetlenül előtte áll (legfeljebb 1 sor van köztük)
#  (b) szülő nélkül: a közvetlenül fölötte álló, hívószám nélküli sor szövege (kétsoros tétel első sora)
import pandas as pd, re
t29=pd.read_csv('/mnt/user-data/uploads/AI_BP_TELEFON/04_adat_ocr/031_BPTEL_1929-05_tetelek_v26.csv',sep=';',dtype=str,encoding='utf-8-sig')
t29['pg']=t29.page.astype(int); t29['cl']=t29.col.astype(int); t29['yy']=t29.id.str.split('-').str[3].str.extract(r'(\d+)')[0].astype(float)
o=t29.sort_values(['pg','cl','yy'],kind='stable').reset_index(drop=True)
pos={i:k for k,i in enumerate(o['id'])}
P=t29.drop_duplicates('id').set_index('id')
R=pd.read_pickle('pontok/parositas_nyers.pkl'); m=R[1929].drop_duplicates('id')
ures=m.nev.fillna('').str.strip().str.len()<2
UJ=pd.read_pickle('pontok/mozgatas_elo.pkl')[1929][1]
ujn=set(UJ[UJ.nev_a.fillna('').astype(str).str.strip().str.len()<2].id)
s=t29[t29.id.isin(set(m.loc[ures,'id'])|ujn)].drop_duplicates('id').copy()
rows=[]
for _,r in s.iterrows():
    k=pos[r.id]; d=dict(ev=1929,id=r.id,uj_pont=r.id in ujn,kat='',jelleg_sajat=r.jelleg,utca=r.utca,hazszam=r.hazszam,szam=r.szam,raw=r.raw,page=r.pg,col=r.cl,yy=r.yy)
    if isinstance(r.szulo,str) and r.szulo in pos:
        tav=k-pos[r.szulo]; p=P.loc[r.szulo]
        d.update(kat='1929_szulo',tav=tav,szulo_nev=p.nev if isinstance(p.nev,str) else None,szulo_jelleg=p.jelleg if isinstance(p.jelleg,str) else None)
    else:
        e=o.loc[k-1] if k>0 else None
        if e is not None and e.pg==r.pg and e.cl==r.cl and not (isinstance(e.szam,str) and e.szam.strip()):
            d.update(kat='1929_elozo_sor',farok=(e.raw or '').strip(' .,:;—-_|'),elozo_tipus=e.type)
        else:
            d.update(kat='1929_lista',farok=None,elozo_tipus=None if e is None else e.type)
    rows.append(d)
X=pd.DataFrame(rows)
X.to_pickle('pontok/nevtelen_1929.pkl')
print(X.kat.value_counts().to_dict()); print(X[X.kat=='1929_szulo'].tav.le(2).sum())
