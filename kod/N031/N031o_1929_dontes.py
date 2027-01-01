# N031o – 1929: a szülőtételből átvett név szabálya
#  – csak ha a szülő legfeljebb 2 sorral előbb áll (olvasási sorrendben), és van neve (vagy fejléc-főtétel: név nélküli főtétel jellegszövege);
#  – ha a saját szöveg személynévvel kezdődik (Vezetéknév Keresztnév …), a saját szöveg a név (önálló előfizető vagy a cég vezetőjének lakása).
import pandas as pd, re, unicodedata
fold=lambda s: unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode()
X=pd.read_pickle('pontok/nevtelen_1929.pkl')
t29=pd.read_csv('/mnt/user-data/uploads/AI_BP_TELEFON/04_adat_ocr/031_BPTEL_1929-05_tetelek_v26.csv',sep=';',dtype=str,encoding='utf-8-sig').drop_duplicates('id').set_index('id')
NAGY='A-ZÁÉÍÓÖŐÚÜŰ'; KIS='a-záéíóöőúüű'
SZEMELY=re.compile(rf'^[\W\d_]{{0,4}}([{NAGY}{KIS}][{KIS}]{{2,}}(?:-[{NAGY}][{KIS}]+)?\s+(?:[{NAGY}]\.\s*)?[{NAGY}][{KIS}]{{2,}})')
def tiszta(s): return re.sub(r'\s+',' ',re.sub(r'^[\W\d_]{0,4}','',s or '')).strip(' ,.:;!|')
def dont(r):
    if r.kat!='1929_szulo' or r.tav>2: return None
    sajat=r.jelleg_sajat if isinstance(r.jelleg_sajat,str) else ''
    m=SZEMELY.match(sajat)
    sz=t29.loc[r.id,'szulo']; p=t29.loc[sz]
    if m:
        nv=tiszta(sajat); megj='saját szöveg (személynévvel kezdődik)'
        if nv[:1].islower():   # lemaradt kezdőbetű: a betűrendben szomszédos főtétel nevéből, különben „…” jelzi
            ref=p.nev if isinstance(p.nev,str) else ''
            k=next((k for k in (1,2) if len(ref)>k and fold(ref[k:])[:2]==fold(nv)[:2]),None)
            if k: nv=ref[:k]+nv; megj+=f'; kezdőbetű a szomszédos főtételből ({ref[:k]})'
            else: nv='…'+nv; megj+='; a kezdőbetű olvashatatlan'
        return dict(nev=nv,jelleg='',modszer=megj)
    if isinstance(p.nev,str) and len(p.nev.strip())>=2: nev=p.nev.strip()
    elif p.type in ('fo','szam_nelkul') and isinstance(p.jelleg,str) and len(p.jelleg.strip())>=3: nev=tiszta(p.jelleg.split(':')[0])
    else: return None
    return dict(nev=nev,jelleg=tiszta(sajat),modszer=f'főtételből (közvetlenül előtte, {int(r.tav)} sor)')
if __name__=='__main__':
    D=X.apply(dont,axis=1)
    print('elfogadva',D.notna().sum(),'/',(X.kat=='1929_szulo').sum())
    print(pd.Series([d['modszer'][:12] for d in D.dropna()]).value_counts())
    X['dontes']=D; X.to_pickle('pontok/nevtelen_1929_dontes.pkl')
