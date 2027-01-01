import csv, re, unicodedata, json, glob
B='/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/'
FILES={1906:B+'1906/068_BPTEL_1906-11_geokodolt.csv',1917:B+'1917/075_BPTEL_1917_geokodolt.csv',
 1929:B+'035_BPTEL_1929-05_geokodolt.csv',1936:B+'1936/077_BPTEL_1936_geokodolt.csv',
 1948:B+'1948/077_BPTEL_1948_geokodolt.csv',1949:B+'1949/077_BPTEL_1949_geokodolt.csv',1950:B+'1950/077_BPTEL_1950_geokodolt.csv'}
def strip(s): return ''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn')
TYPES=[(r'\b(utcza|utca|u)\b\.?','utca'),(r'\b(ut|utja)\b','ut'),(r'\b(korut|krt)\b\.?','korut'),(r'\b(ter|tere)\b','ter'),
 (r'\b(rakpart|rkp)\b\.?','rakpart'),(r'\bfasor\b','fasor'),(r'\bkoz\b','koz'),(r'\bsor\b','sor'),(r'\bsetany\b','setany')]
def street_key(s):
    s=strip(s or '').lower()
    s=re.sub(r'[\-\.,]',' ',s); s=re.sub(r'\s+',' ',s).strip()
    for p,r in TYPES: s=re.sub(p,r,s)
    return s.strip()
def house_nums(h):
    h=(h or '').strip()
    m=re.match(r'^(\d+)\s*(?:[-–/]\s*(\d+))?',h)
    if not m: return set()
    a=int(m.group(1)); b=m.group(2)
    if b and int(b)>a and int(b)-a<=8: return set(range(a,int(b)+1,2 if (int(b)-a)%2==0 else 1))
    if b: return {a,int(b)}
    return {a}
def split_cim(cim):
    m=re.match(r'^(.*?)[\s\-]+(\d+(?:\s*[-–/]\s*\w+)?)\s*\.?\s*$',(cim or '').strip())
    return (m.group(1),m.group(2)) if m else (cim,'')
def load():
    rows=[]
    for vol,f in FILES.items():
        for r in csv.DictReader(open(f,encoding='utf-8-sig'),delimiter=';'):
            if vol==1929:
                nev=r['nev']; full=(r['nev']+', '+r['jelleg']).strip(', '); ut=r['utca']; hsz=r['hazszam']; mai=r['geo_mai_utca']
                lat,lon,prec=r['geo_lat'],r['geo_lon'],r['geo_pontossag']; rid=r['id']; ker=r['kerulet']
                if r['type'] and r['type']!='fo' and not nev: continue
            elif vol in (1906,1917):
                full=r['teljes_nev']; nev=full.split(',')[0].split('.')[0] if full else ''
                ut=r['utca']; hsz=r['hsz']; mai=r['mai_utca']; lat,lon,prec=r['lat'],r['lon'],r['geo_pontossag']
                rid=f"{vol}-{r['oldal']}-{r.get('hasab','')}-{r['szam']}"; ker=r['kerulet']
            else:
                nev=r['nev']; full=r['teljes_nev']; ut,hsz=split_cim(r['cim']); mai=r['mai_utca']
                lat,lon,prec=r['lat'],r['lon'],r['geo_pontossag']; rid=r['id']; ker=r['kerulet']
            if not (nev or full): continue
            rows.append(dict(vol=vol,id=rid,nev=nev,full=full,ker=ker,utca=ut,hsz=hsz,mai=mai,
                sk_hist=street_key(ut),sk_mai=street_key(mai),nums=sorted(house_nums(hsz)),
                lat=float(lat) if lat else None,lon=float(lon) if lon else None,prec=prec))
    return rows
if __name__=="__main__":
    import collections
    rows=load()
    json.dump(rows,open('/home/claude/g021/pb.json','w'),ensure_ascii=False)
    print(collections.Counter(r['vol'] for r in rows))
