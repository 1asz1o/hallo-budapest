
# 243 – nyári/téli olvasatok geokódolása (házszám → utca → városrész → település)
import math, re, numpy as np, pandas as pd
def merc2ll(x,y): return (2*math.atan(math.exp(y/6378137))-math.pi/2)*180/math.pi, x/6378137*180/math.pi
def nk(s): return re.sub(r'[^a-z]','',sa(str(s).lower()))
PL={}
for _,r in P.iterrows():
    k=nk(r.NAME)
    if k and k not in PL: PL[k]=merc2ll(r._x,r._y)+(r.NAME,'telepules')
BPL={}
for _,r in BP.iterrows():
    k=nk(r.NAME)
    if k: BPL[k]=merc2ll(r._x,r._y)+(r.NAME,'varosresz')
# régi nevek → mai gazetteer-név
ALIAS={'pesthidegkut':'pesthidegkut','ujpest':'ujpest','kispest':'kispest','rakospalota':'rakospalota','pestszenterzsebet':'pesterzsebet',
       'erzsebetfalva':'pesterzsebet','pestszentlorinc':'pestszentlorinc','matyasfold':'matyasfold','rakosszentmihaly':'rakosszentmihaly',
       'cinkota':'cinkota','rakoshegy':'rakoshegy','rakosliget':'rakosliget','rakoscsaba':'rakoscsaba','rakoskeresztur':'rakoskeresztur',
       'budafok':'budafok','budatetenyi':'budateteny','budateteny':'budateteny','nagyteteny':'nagyteteny','csepel':'csepel','sasad':'sasad',
       'svabhegy':'svabhegy','zugliget':'zugliget','huvosvolgy':'huvosvolgy','rozsadomb':'rozsadomb','sashegy':'sashegy','farkasret':'farkasret',
       'normafa':'normafa','szechenyihegy':'szechenyihegy','janoshegy':'janoshegy','pasarét':'pasaret','pasaret':'pasaret','remetekertvaros':'remetekertvaros',
       'gellerthegy':'gellerthegy','kissvabhegy':'kissvabhegy','orbanhegy':'orbanhegy','martonhegy':'martonhegy','lipotmezo':'lipotmezo','torokvesz':'torokvesz',
       'csillaghegy':'csillaghegy','romaifurdo':'romaifurdo','bekasmegyer':'bekasmegyer','pesthidegkutligetek':'pesthidegkut'}
STKEYS=list(ST.index)
ROMR=re.compile(r'^\s*(XIV|XIII|XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I)\b\.?\s*',re.I)
def lookup_place(tok):
    k=nk(tok); k=ALIAS.get(k,k)
    if k in BPL: return BPL[k]
    if k in PL: return PL[k]
    return None
def geokod(addr):
    a=str(addr or '').strip(' .,;')
    if not a: return (np.nan,np.nan,'','')
    a=re.sub(r'\(.*?\)','',a).strip()
    m=ROMR.match(a); ker=''
    if m: ker=m.group(1).upper(); a=a[m.end():].strip()
    # településnév elöl (pl. 'Göd 16', 'Mátyásföld Cserhát-u 9', 'Gödöllő 45')
    t=re.match(r'^([A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]+(?:[- ][A-ZÁÉÍÓÖŐÚÜŰ]?[a-záéíóöőúüű]+)?)(?=[\s,]|$)',a)
    if t and not re.search(r'(út|u|utca|tér|krt|körút|sor|lejtő|dűlő|köz|rkp|fasor|sétány)\b',t.group(1)):
        pl=lookup_place(t.group(1))
        if pl is not None and not ker:
            rest=a[t.end():].strip(' ,')
            return (pl[0],pl[1],pl[3],pl[2])
    # budapesti utca
    mm=re.match(r'(.*?)[\s,]*(\d+)(?:\s*[/\-]\s*\d+)?(?:\s*/?\s*[a-hA-H])?\s*$',a); st=(mm.group(1) if mm else a); h=(mm.group(2) if mm else '')
    st=st.split(',')[-1].strip() if ',' in st else st
    sk=skey(st)
    if len(sk)>=3:
        for key,tab,lev in [((ker,sk,h),EXK,'hazszam'),((sk,h),EX,'hazszam'),((ker,sk),STK,'utca'),(sk,ST,'utca')]:
            if (lev=='hazszam' and not h) or (key[0]=='' and tab is EXK) or (tab is STK and not ker): continue
            try:
                v=tab.loc[key]; 
                if isinstance(v,pd.DataFrame): v=v.iloc[0]
                return (float(v.lat),float(v.lon),lev,st)
            except KeyError: pass
    if len(sk)>=5:
        from difflib import get_close_matches
        cm=get_close_matches(sk,STKEYS,n=1,cutoff=0.86)
        if cm:
            sk2=cm[0]
            for key,tab,lev in [((ker,sk2,h),EXK,'hazszam'),((sk2,h),EX,'hazszam'),((ker,sk2),STK,'utca'),(sk2,ST,'utca')]:
                if (lev=='hazszam' and not h) or (tab is EXK and not ker) or (tab is STK and not ker): continue
                try:
                    v=tab.loc[key]
                    if isinstance(v,pd.DataFrame): v=v.iloc[0]
                    return (float(v.lat),float(v.lon),lev+'_kozelito',st)
                except KeyError: pass
    # városrész (Svábhegy, Hűvösvölgy …), dűlőnév első tagja
    segs=[x.strip() for x in a.split(',')]
    for tok in [st, st.split()[0] if st.split() else '', re.sub(r'(i|y)?\s*d[űu]l[őo].*$','',st)]+segs+[x.split()[0] for x in segs if x.split()]:
        pl=lookup_place(tok)
        if pl is not None: return (pl[0],pl[1],pl[3],pl[2])
    return (np.nan,np.nan,'nincs',a)
