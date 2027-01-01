
# 243 – automatikus szabályok a nyári/téli olvasatokra (strukturált kötetek: 1929, 1936, 1947–1950)
import pandas as pd, re, os
R='C:/Users/ffuk/Downloads/AI_BP_TELEFON/'
SPEC={'1929':'04_adat_ocr/031_BPTEL_1929-05_tetelek_v26.csv','1936':'04_adat_ocr/1936/077_tetelek_1936.csv',
      '1947':'04_adat_ocr/1947/196_tetelek_1947.csv','1948':'04_adat_ocr/1948/077_tetelek_1948.csv',
      '1949':'04_adat_ocr/1949/077_tetelek_1949.csv','1950':'04_adat_ocr/1950/077_tetelek_1950.csv'}
O=pd.read_csv('nyar/olvasat_adat.csv',sep=';',dtype=str).fillna('')
def cim(r):
    t=str(r.get('telepules','') or '')
    a=' '.join(x for x in [str(r.get('kerulet','') or ''),str(r.get('utca','') or ''),str(r.get('hazszam','') or '')] if x and x!='nan').strip()
    if t and t not in ('Budapest','nan'): a=(t+' '+a).strip()
    return a
LAK=re.compile(r'^\W*lak[áa]s',re.I); NYL=re.compile(r'nyaral[óo]j|ny[áa]ri\s+lak|ny[áa]ron',re.I)
IRODA=re.compile(r'irod|üzlet|iroda|gyár|raktár|telep|igazgatós|központ|fiók',re.I)
O['szabaly']=''
for vol,f in SPEC.items():
    T=pd.read_csv(R+f,sep=';',dtype=str,encoding='utf-8-sig').fillna('')
    ch=T[T.szulo!=''].groupby('szulo')
    kids={k:g for k,g in ch}
    for i in O.index[O.vol==vol]:
        rid=O.at[i,'id']; base=rid.split('-v')[0] if re.search(r'-v[a-z]$',rid) else rid
        g=kids.get(base)
        if g is None: continue
        lak=g[g.jelleg.str.match(LAK) & ~g.jelleg.str.contains(NYL)]
        nyl=g[g.jelleg.str.contains(NYL)]
        rules=[]
        if len(lak):
            a=cim(lak.iloc[0].to_dict())
            if a and O.at[i,'tipus2'] in ('parositott','nyari_tetel','idenyuzem_nyari'):
                if O.at[i,'tel_olv']!=a: rules.append('tel=lakasa')
                O.at[i,'tel_olv']=a
        if O.at[i,'tipus2'] in ('nyari_tetel',) and len(nyl):
            a=cim(nyl.iloc[0].to_dict())
            main=T[T.id==base]
            if a:
                O.at[i,'nyar_olv']=a
                if not len(lak) and len(main): O.at[i,'tel_olv']=cim(main.iloc[0].to_dict())
                O.at[i,'tipus2']='parositott'; rules.append('nyar=alsor')
        O.at[i,'szabaly']=','.join(rules)
# 1936 / 194x: üres névvel, több tételt összevonó sorok jelölése
O['gyanus_osszevont']=((O.nev.str.strip()=='') & (O.raw.str.len()>140)).astype(int)
O.to_csv('nyar/olvasat_adat_v2.csv',sep=';',index=False,encoding='utf-8')
print(O.groupby('vol').szabaly.apply(lambda s:(s!='').sum()).to_dict())
print(O.groupby(['vol','tipus2']).size().unstack(fill_value=0).to_string())
print('gyanus_osszevont',O.groupby('vol').gyanus_osszevont.sum().to_dict())
