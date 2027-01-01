# N031 – gyanús célhely: az utca típusa (utca/út/tér/körút/rakpart …) a nyomtatott cím és a mai utcanév között nem fér össze
import re, unicodedata
fold=lambda s: unicodedata.normalize('NFKD',(s if isinstance(s,str) else '').lower()).encode('ascii','ignore').decode()
TIP=[('korut','krt|korut'),('rakpart','rkp|rakpart'),('ter','ter|tere'),('utja','utja'),('ut','ut'),('utca','u|utca|utcza'),('koz','koz'),('sor','sor|fasor'),('lepcso','lepcso'),('setany','setany'),('lejto','lejto'),('telep','telep'),('park','park')]
def _bont(s):
    s=fold(s); s=re.sub(r'^\s*[ivxl]{1,5}\.\s*','',s); s=re.sub(r'[\d/.,]+[a-z]?\.?\s*$','',s).strip()
    w=[x.strip('.') for x in re.split(r'[\s\-]+',s) if x.strip('.')]
    for k in range(len(w)-1,max(-1,len(w)-4),-1):
        for t,pat in TIP:
            if re.fullmatch(pat,w[k]): return t,''.join(w[:k])[:5]
    return '?',''.join(w)[:5]
INCOMPAT={('rakpart','korut'),('rakpart','ter'),('ter','rakpart'),('korut','ter'),('korut','rakpart'),('ter','korut'),('utca','korut'),('ut','korut'),
          ('korut','utca'),('korut','ut'),('rakpart','utca'),('rakpart','ut'),('utca','rakpart'),('ut','rakpart')}
def gyanus(cim,mai,d,forras):
    """True, ha a célhely valószínűleg rossz utcatípusra mutat (csak az N016/N022 gépi döntéseinél)"""
    if not isinstance(forras,str) or not (forras.startswith('N016') or forras.startswith('N022')): return False
    t1,s1=_bont(cim); t2,s2=_bont(mai)
    if t1=='?' or t2=='?' or t1==t2 or t1=='utja': return False   # „… útja” (pl. Mártírok útja) rendszerint átnevezett utca
    if (t1,t2) in INCOMPAT: return True
    if s1 and s1==s2:
        if {t1,t2}=={'utca','ut'}: return d is not None and d>=1500
        return True
    return False
