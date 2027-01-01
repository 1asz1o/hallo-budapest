
import pandas as pd, re, os, numpy as np, json, unicodedata
C=pd.read_csv('nyar/jeloltek.csv',sep=';',dtype=str)
for c in ['page','col','ncol','sorok','scale']: C[c]=C[c].astype(int)
for c in ['y','tel_lat','tel_lon','nyar_lat','nyar_lon']: C[c]=pd.to_numeric(C[c],errors='coerce')
def sa(s): return ''.join(c for c in unicodedata.normalize('NFD',str(s)) if unicodedata.category(c)!='Mn')
ROMAI=r'(?:XIV|XIII|XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I|1|11|L|l)'

BIZNAME=re.compile(r'(\br\.?\s?-?\s?t\b\.?|\brt\b\.?|\bkft\b|társa\b|egyesület|egylet|\bklub\b|\bclub\b|szövetkezet|\bbank\b|vállalat|gyár\b|kórház|szanatórium|iskola|intézet|\bmozi\b|színház|fürdő|strand|uszoda|vendéglő\b|étterem|kerthelyiség|csónakház|szálló|panzió|penzió|üdülő|kávéház|cukrászd|büfé|kioszk|tábor\b|\bpark\b|kirándul|turista|sport|polgármesteri|hivatal\b|posta|\bmáv\b|telepe?\b)',re.I)
BIZJEL=re.compile(r'(vendéglő\b|étterem|kerthelyiség|csónakház|csónakbázis|strand|fürdő|uszoda|szálló|panzió|penzió|üdülő|szanatórium|mozi|kioszk|büfé|cukrászd|kávéház|sportpálya|sporttelep|tábor\b|kirándulóhely|vendéglője|kertje)',re.I)
PERS=re.compile(r'(\big\.|\bíg\b|igazg|vezérig|elnök|főtisztv|tisztv|ügyvéd|orvos|mérnök|gyógyszerész|\bdr\.|özv|igazgató|tanár|bíró|tanácsos|kereskedő|keresk\b|gyáros|nagykeresk)',re.I)
def is_biz(name,jel):
    n=re.split(r'\bny[áa]ron\b',name,flags=re.I)[0]
    j=re.split(r'\bny[áa]ron\b|\b(?:XIV|XIII|XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I)\.\s',jel,flags=re.I)[0]
    if re.search(r'nyaralója|nyári lakása|lakása',n+' '+j,re.I) and not BIZNAME.search(n): return False
    pers=bool(PERS.search(n+' '+j)) and bool(re.match(r'^\s*[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]+\s+[A-ZÁÉÍÓÖŐÚÜŰ]',n))
    return bool((BIZNAME.search(n) and not pers) or BIZJEL.search(j))
# nyáron ... (télen ...) kivonat a nyers szövegből
NYR=re.compile(r'ny[áa]ron\s*[:;,!.\-]*\s*(?P<s>.*?)(?:\s*,?\s*t[ée]len\s*[:;,!.\-]*\s*(?P<w>.*?))?(?=$|\s(?:Aut|AL|▲L|Ant)\b|\s\d-\d{3}-\d{2}|\s\d{3}-\d{3}\b|\s\d{2,3}-\d{2}\b)',re.I)
def nyaron_frag(raw):
    m=NYR.search(raw or '')
    if not m: return None,None
    s=(m.group('s') or '').strip(' ,.;'); w=(m.group('w') or '').strip(' ,.;') if m.group('w') else None
    return s or None, w or None
C['tipus2']=''
C['nyar_olv']=''; C['tel_olv']=''
for i,r in C.iterrows():
    k=r.kind; raw=str(r.raw)
    biz=is_biz(str(r.nev) if pd.notna(r.nev) else str(r.raw)[:60], str(r.jelleg) if pd.notna(r.jelleg) else '')
    if 'nyaron' in k:
        s,w=nyaron_frag(raw)
        if pd.notna(r.nyar_utca) or pd.notna(r.nyar_telep):
            s2=' '.join(str(x) for x in [r.nyar_ker if pd.notna(r.nyar_ker) else '', r.nyar_utca if pd.notna(r.nyar_utca) else '', r.nyar_hsz if pd.notna(r.nyar_hsz) else ''] if x).strip()
            if pd.notna(r.nyar_telep) and str(r.nyar_telep)!='Budapest': s2=f'{r.nyar_telep} {s2}'.strip()
            s=s2 or s
        tel=' '.join(str(x) for x in [r.tel_ker if pd.notna(r.tel_ker) else '', r.tel_utca if pd.notna(r.tel_utca) else '', r.tel_hsz if pd.notna(r.tel_hsz) else ''] if x).strip()
        if pd.notna(r.tel_telep) and str(r.tel_telep) not in ('Budapest','nan',''): tel=f'{r.tel_telep} {tel}'
        C.at[i,'nyar_olv']=s or ''; C.at[i,'tel_olv']=(w or tel)
        C.at[i,'tipus2']='idenyuzem_nyari' if biz else 'parositott'
    elif 'nyari_all' in k or 'nyari_lak' in k or 'nyaralo' in k:
        a=' '.join(str(x) for x in [r.tel_ker if pd.notna(r.tel_ker) else '', r.tel_utca if pd.notna(r.tel_utca) else '', r.tel_hsz if pd.notna(r.tel_hsz) else ''] if x).strip()
        C.at[i,'nyar_olv']=a; C.at[i,'tipus2']='idenyuzem_nyari' if biz else 'nyari_tetel'
    elif 'teli_all' in k:
        a=' '.join(str(x) for x in [r.tel_ker if pd.notna(r.tel_ker) else '', r.tel_utca if pd.notna(r.tel_utca) else '', r.tel_hsz if pd.notna(r.tel_hsz) else ''] if x).strip()
        C.at[i,'tel_olv']=a; C.at[i,'tipus2']='idenyuzem_teli' if biz else 'teli_tetel'
    elif 'telen' in k:
        C.at[i,'tipus2']='csak_telen'
C['nev2']=[ (n if isinstance(n,str) and n.strip() else str(r)[:60]) for n,r in zip(C.nev,C.raw)]
C.to_csv('nyar/olvasat_adat.csv',sep=';',index=False,encoding='utf-8')
print(C.groupby(['vol','tipus2']).size().unstack(fill_value=0))
print(C[C.tipus2=='parositott'][['vol','nev','nyar_olv','tel_olv']].sample(12,random_state=3).to_string())
