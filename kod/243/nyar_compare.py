
import pandas as pd, re, os, json, unicodedata
from difflib import SequenceMatcher
exec(open('nyar_geo.py',encoding='utf-8').read().split('recs=[]')[0])   # sa, skey
O=json.load(open(r'C:\Users\ffuk\Downloads\AI_BP_TELEFON\24_nyari_lakcimek\munka\ocr2.json',encoding='utf-8'))
C=pd.read_csv('nyar/olvasat_adat.csv',sep=';',dtype=str).fillna('')
def nz(t): return re.sub(r'[^a-z0-9]','',sa(str(t).lower()))
def fz(tok,txt):
    if not tok: return 1.0
    if tok in txt: return 1.0
    n=len(tok); best=0.0
    for L in (n-1,n,n+1):
        for i in range(0,max(1,len(txt)-L+1)):
            r=SequenceMatcher(None,tok,txt[i:i+L]).ratio()
            if r>best: best=r
    return best
ROM=re.compile(r'^\s*(?:XIV|XIII|XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I|IL|L|1|11|T)\b\.?\s*,?\s*')
def parts(a):
    a=str(a); a=ROM.sub('',a)
    m=re.match(r'(.*?)[\s,]*(\d+)\D*$',a.strip())
    st=(m.group(1) if m else a); h=(m.group(2) if m else '')
    # utolsó utcanévszerű tag (városrész előtag elhagyása)
    st=st.split(',')[-1] if ',' in st else st
    return skey(st), h
def check(r):
    txt=nz(O.get(r.id,''))
    res={}
    for side in ['nyar','tel']:
        a=getattr(r,f'{side}_olv')
        if not a: res[side]=None; continue
        sk,h=parts(a)
        s1=fz(sk[:10],txt) if len(sk)>=3 else 0.0
        hok=(h=='' or re.search(r'(?<!\d)'+h+r'(?!\d)',re.sub(r'[^0-9]',' ',sa(O.get(r.id,'')))) is not None)
        res[side]=(round(s1,2),hok,sk,h)
    return res
