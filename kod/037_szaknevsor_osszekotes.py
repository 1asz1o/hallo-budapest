import csv,json,re,difflib,collections,sys,unicodedata
SRC='/mnt/user-data/outputs/AI_BP_TELEFON/05_geokodolas/035_BPTEL_1929-05_geokodolt.csv'
def fold(s): return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',(s or '').lower()).encode('ascii','ignore').decode())
def num(s): return re.sub(r'[^0-9]','',s or '')
A=list(csv.DictReader(open(SRC,encoding='utf-8-sig'),delimiter=';'))
bynum=collections.defaultdict(list); byadr=collections.defaultdict(list)
for i,a in enumerate(A):
    n=num(a['szam'])
    if len(n)==5: bynum[n].append(i)
    if a['utca'] and a['hazszam']: byadr[(a['kerulet'],fold(a['utca'])[:10],num(a['hazszam'])[:3])].append(i)
def sim(x,y):
    x,y=fold(x)[:30],fold(y)[:30]
    if not x or not y: return 0
    return max(difflib.SequenceMatcher(None,x,y).ratio(), 1.0 if (len(x)>=6 and (x in y or y in x)) else 0)
def link(E):
    out=[]
    for e in E:
        n=num(e['szam']); best=(0,None,'')
        nums=[n]+[num(t) for t in re.split(r'[,;]',e.get('tovabbi_szam') or '') if len(num(t))==5]
        cands=[i for m in nums for i in bynum.get(m,[])]
        for i in cands:
            a=A[i]; s=sim(e['nev'],a['nev'])+(0.15 if a['kozpont']==e['kozpont'] else 0)+(0.1 if fold(a['utca'])[:6]==fold(e['utca'])[:6] and e['utca'] else 0)
            if s>best[0]: best=(s,i,'hivoszam')
        if best[0]<0.6:
            for i in byadr.get((e['kerulet'],fold(e['utca'])[:10],num(e['hazszam'])[:3]),[]):
                s=sim(e['nev'],A[i]['nev'])
                if s>=0.7 and s>best[0]: best=(s,i,'cim_nev')
        ok = best[1] is not None and (best[2]=='cim_nev' or best[0]>=0.45 or (len(cands)==1 and best[0]>=0.25))
        a=A[best[1]] if ok else {}
        out.append({**e,'kapcs_id':a.get('id',''),'kapcs_nev':a.get('nev',''),'kapcs_modszer':best[2] if ok else '','kapcs_pont':round(best[0],2) if ok else ''})
    return out
if __name__=='__main__':
    d=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'szak.json'))
    L=link(d['E']); c=collections.Counter(x['kapcs_modszer'] for x in L); print(len(L),c)
    for x in [x for x in L if not x['kapcs_modszer']][:15]: print('  -',x['nev'],x['kozpont'],x['szam'],'|',x['raw'][:80])
    json.dump(L,open('szak_link.json','w'),ensure_ascii=False)
