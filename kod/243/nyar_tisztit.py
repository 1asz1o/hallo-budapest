
# 243 – olvasatok tisztítása (sorvégi elválasztás, római szám OCR-változatok, cím utáni szemét)
import re
ROMFIX={'L':'I','l':'I','1':'I','Í':'I','T':'I','Il':'II','IL':'II','11':'II','Ii':'II','HI':'III','Ill':'III','IIl':'III','lII':'III','Vili':'VIII','VIlI':'VIII','VII1':'VIII','Vlll':'VIII','VIl':'VII','Vl':'VI','VI1':'VII','IIV':'IV','lV':'IV','lX':'IX','Xl':'XI'}
ROMS=['XIV','XIII','XII','XI','X','IX','VIII','VII','VI','V','IV','III','II','I']
def tisztit(a):
    a=str(a or '').replace('\u00ad','').replace('„',',')
    a=re.sub(r'(\w)\s*[-\ufffd]\s+([a-záéíóöőúüű])',r'\1\2',a)   # sorvégi elválasztás
    a=a.replace('\ufffd','')
    a=re.sub(r'\s+',' ',a).strip(' ,.;:')
    # vezető kerületszám
    m=re.match(r'^([A-Za-zÍ1]{1,4})\s*[\.,]+\s*,?\s*',a)
    if m:
        t=m.group(1); t2=ROMFIX.get(t,t)
        if t2 in ROMS: a=t2+' '+a[m.end():]
    # cím vége: első házszám (+ /szám, betű) után levágás
    m=re.match(r'^(.*?[A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű\.\-]\s*,?\s*\d+(?:\s*[/\-]\s*\d+)?(?:\s*/?\s*[a-hA-H](?![a-záéíóöőúüű]))?)(?=$|[\s\.,;])',a)
    if m: a=m.group(1)
    a=re.sub(r'([a-záéíóöőúüű])\.\s+([A-ZÁÉÍÓÖŐÚÜŰ])',r'\1, \2',a)
    a=re.sub(r'^((?:XIV|XIII|XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I) ),\s*',r'\1',a)
    a=re.sub(r'\s*,\s*',', ',a); a=re.sub(r'\s+',' ',a).strip(' ,.;:')
    a=re.sub(r'(\d)\s*/\s*',r'\1/',a)
    return a
