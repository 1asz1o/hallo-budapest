import json, time, urllib.request, sys
URL="https://fortepan.hu/api/elastic/prod/media/_search"
FIELDS=["mid","year","description","varos_name","orszag_name","helyszin_name","cimke_name","adomanyozo_name","szerzo_name","latlon","_language"]
out=open(sys.argv[1],"w",encoding="utf-8")
after=None; n=0
while True:
    q={"size":2000,"_source":FIELDS,"sort":[{"mid":"asc"}],
       "query":{"bool":{"filter":[{"term":{"_language":"hu"}}]}}}
    if after: q["search_after"]=after
    req=urllib.request.Request(URL,data=json.dumps(q).encode(),headers={"Content-Type":"application/json"})
    d=json.load(urllib.request.urlopen(req,timeout=60))
    hits=d["hits"]["hits"]
    if not hits: break
    for h in hits:
        out.write(json.dumps(h["_source"],ensure_ascii=False)+"\n")
    n+=len(hits); after=hits[-1]["sort"]
    print(n,flush=True); time.sleep(0.4)
out.close()
