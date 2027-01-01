import json,collections,re
R={int(k):v for k,v in json.load(open('R.json')).items()}
NYOM={'hátlap','fényképtartó tasak','reklámlap','képeslap','nyomtatvány','névjegy','levelezőlap','meghívó'}
KUL={'épület','utcakép','homlokzat','üzletportál','kirakat','cégtábla','bérház','erkély','kapu','épületkár','épületdísz','tűzfal','neon felirat','neonreklám','háborús kár','golyónyom','állvány','építkezés','modern építészet','palota','villa','templom','épületbontás','sarokház','járda','utca','tér','hirdetőoszlop','telefonfülke','lépcsőház bejárat','portál','gázlámpa','középület','toronyház','szecesszió','eklektikus építészet','neoreneszánsz','historizmus','napellenző','redőny','ablak','kapualj','járókelő','villamos','lovaskocsi','automobil','teherautó','forgalom','bauhaus'}
BEL={'enteriőr','üzletbelső','belső udvar','körfolyosó','udvar','lépcsőház','étterem','eszpresszó','cukrászda','fodrászat','iroda','tanterem','műhely','lakás','szoba','bútor','pult','kávéház','kocsma','presszó','konyha','raktár','üzem','gyárcsarnok','tornaterem','színpad','ebédlő','nappali','hálószoba','folyosó'}
def kat(r):
    t=set(r.get('cimke_name',[])); d=(r.get('description') or [''])[0].lower()
    if t&NYOM: return 2
    if 'műterem' in t and not (t&{'épület','utcakép','homlokzat','üzletportál','kirakat','cégtábla'}): return 2
    if t&{'épület','utcakép','homlokzat','üzletportál','kirakat','cégtábla','bérház','erkély','kapu','épületkár','épületdísz','tűzfal','neon felirat','épületbontás','modern építészet','építkezés','állvány','golyónyom','háborús kár'}: return 0
    if t&BEL or re.search(r'enteriőr|belső|teremben|lakásában|lakásból|szedőterem|irodájában|szerkesztőség|műhelyében|üzemében|székházában|alatti|presszó|kávéház|udvar',d): return 1
    if re.search(r'homlokzat|ház előtt|előtt|a ház|házak|épület|kapu|sarok|portál|kirakat|üzletsor|bérház|palota|balra|jobbra|szemben|torkolat|felé|látkép|kilátás|utcából|felől|háttérben|szálló|gyár|templom',d): return 0
    if t&KUL: return 0
    return 3
if __name__=='__main__':
    c=collections.Counter(kat(r) for r in R.values()); print(c)
    import random; random.seed(1)
    for k in range(4):
        print('---',k)
        xs=[r for r in R.values() if kat(r)==k]
        for r in random.sample(xs,8): print(r['mid'][0],r.get('cimke_name'),(r.get('description') or [''])[0][:90])
