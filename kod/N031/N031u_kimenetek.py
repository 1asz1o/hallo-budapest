# N031u – a névpótlás kimenetei: tételenkénti tábla (BELSO), összesítés, a szemrevételezett minták ítéletei
import pandas as pd, json
N=pd.read_pickle('pontok/nevek_osszes.pkl')
KAT={'al_0':'tétel eleji folytatósor (elveszett névsor)','fo_0':'főtétel, név nélkül','folytatas_0':'folytatósor','al_>0':'lista tétele a blokk közepén (fejléc nélkül)',
     '1929_szulo':'1929: folytatósor főtétellel','1929_elozo_sor':'1929: kétsoros tétel, fölötte szám nélküli sor','1929_lista':'1929: lista tétele, fejléc nélkül'}
N['eset']=N.kat.map(KAT)
N['allapot']=N.modszer.notna().map({True:'pótolva',False:'nem pótolható biztosan'})
cols=['ev','nyers_id','uj_pont','szam','eset','allapot','nev','jelleg','modszer','megj','jelolt','elso_sor']
for c in cols:
    if c not in N: N[c]=None
N[cols].rename(columns={'ev':'év','nyers_id':'tétel_azonosító','uj_pont':'új_pont','szam':'hívószám','nev':'visszaállított_név','jelleg':'jelleg_1929',
    'jelolt':'nyers_jelölt','elso_sor':'lapkép_olvasat_első_sor'}).to_csv('N031_nevpotlas_tetelenkent_BELSO.csv',sep=';',index=False,encoding='utf-8-sig')
T=N.groupby('ev').agg(nev_nelkul=('nyers_id','size'),potolva=('modszer',lambda s:s.notna().sum()))
M=N[N.modszer.notna()].assign(m=lambda d:d.modszer.str.replace(r' \(.*','',regex=True).str.split(':').str[0]).groupby(['ev','m']).size().unstack(fill_value=0)
print(T.to_string()); print(M.to_string())
S=dict(nev_nelkul=int(len(N)),potolva=int(N.modszer.notna().sum()),evenkent={str(k):{'nev_nelkul':int(v.nev_nelkul),'potolva':int(v.potolva)} for k,v in T.iterrows()},
       modszerenkent={str(k):{m:int(x) for m,x in v.items() if x} for k,v in M.iterrows()})
json.dump(S,open('N031_nev_stat.json','w'),ensure_ascii=False,indent=1)
