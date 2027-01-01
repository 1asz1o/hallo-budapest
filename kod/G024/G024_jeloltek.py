import json,csv,collections,os,re,sys
G='/home/claude/g021/'; U='/mnt/user-data/uploads/AI_BP_TELEFON/'
os.chdir(G); sys.path.insert(0,G)
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from match_names import pb_key
from load_pb import street_key, house_nums
pb=json.load(open('pb.json'))
A=json.load(open('links_addr_clean.json')); N=json.load(open('links_names.json'))
raw={}
for l in open('fortepan_hu.jsonl'):
    r=json.loads(l); raw[r['mid'][0]]=r
os.chdir('/home/claude/g024')
# phonebook groups
key_vol=collections.defaultdict(lambda:collections.Counter())
grp=collections.defaultdict(list)   # (key, street, num) -> entries
for r in pb:
    k=pb_key(r['nev'])
    if not k: continue
    key_vol[k][r['vol']]+=1
    s=r['sk_mai'] or r['sk_hist']; n=r['nums'][0] if r['nums'] else None
    if s and n is not None: grp[(k,s,n)].append(r)
def rarity(k): return max(key_vol[k].values())
# photos per pb entry
ph_of=collections.defaultdict(set)
for l in A: ph_of[l['pb_id']].add(l['mid'])
named=collections.defaultdict(set)
for o in N:
    if o['tier'] in 'AB': named[o['key']].add(o['mid'])
# other sources by name key
def load_names(path,delim,col,tag,addrcols=None):
    d=collections.defaultdict(list)
    with open(path,encoding='utf-8-sig') as f:
        for row in csv.DictReader(f,delimiter=delim):
            k=pb_key(row.get(col) or '')
            if k: d[k].append((tag,{c:row.get(c,'') for c in (addrcols or [])}))
    return d
SRC=[load_names(U+'12_ingatlan_cimtar/177_haztulajdonosok_1926.csv',';','tulajdonos_nev','haz1926',['utca','hazszam','kerulet']),
     load_names(U+'12_ingatlan_cimtar/174_hazjegyzek_1931.csv',';','tulajdonos_nev','haz1931',['utca','hazszam','kerulet']),
     load_names(U+'12_ingatlan_cimtar/048_haztulajdonosok_1933.csv',';','tulajdonos_nev','haz1933',['utca','hazszam','kerulet']),
     load_names(U+'12_ingatlan_cimtar/173_haztulajdonosok_1938.csv',';','tulajdonos_nev','haz1938',['lakcim','kerulet']),
     load_names(U+'12_ingatlan_cimtar/172_ingatlanok_1942.csv',',','tulajdonos_nev','haz1942',['utca','hazszam','kerulet']),
     load_names(U+'19_cegmutato_1921/166_cegmutato_1921_szemelyek.csv',',','szemely','ceg1921',['cegnev','szerep']),
     load_names(U+'11_adatbazis/052_kozjegyzoi_resztvevok.csv',';','nev','kozjegyzo',['foglalkozas','cim_szoveg','okirat_id'])]
other=collections.defaultdict(list)
for d in SRC:
    for k,v in d.items(): other[k]+=v
out=[]
for (k,s,n),ents in grp.items():
    vols=sorted({e['vol'] for e in ents})
    if len(vols)<3: continue
    rare=rarity(k)
    if rare>3: continue
    phs=set().union(*[ph_of[e['id']] for e in ents])
    if not phs: continue
    years=[(raw[m].get('year') or [None])[0] for m in phs]
    inspan=[m for m,y in zip(phs,years) if y and vols[0]-10<=y<=vols[-1]+10]
    o=other.get(k,[]) if rare<=2 else []
    tags=collections.Counter(t for t,_ in o)
    own_here=[x for t,x in o if t.startswith('haz') and street_key(x.get('utca',''))==s and n in house_nums(x.get('hazszam',''))]
    kvols=sorted(key_vol[k])
    score=len(vols)*2+len(kvols)+min(len(tags),5)*2+(4 if own_here else 0)+(3 if inspan else 0)+(5 if named[k]&phs else 0)+(2 if rare==1 else 0)
    ex=sorted(ents,key=lambda e:e['vol'])
    out.append(dict(score=score,key=k,nev=ex[-1]['nev'],cim=f"{ex[-1]['mai'] or ex[-1]['utca']} {n}",kotetek_itt=' '.join(map(str,vols)),kotetek_ossz=' '.join(map(str,kvols)),
        nev_ritkasag=rare,egyeb_forrasok=dict(tags),sajat_haz=bool(own_here),fotok=len(phs),fotok_korban=len(inspan),nevvel_fotón=bool(named[k]&phs),
        foglalkozas=' | '.join(dict.fromkeys(re.sub(r'\s+',' ',e['full'])[:70] for e in ex))[:300],
        foto_peldak=sorted(phs,key=lambda m:abs(((raw[m].get('year') or [1930])[0] or 1930)-1930))[:5]))
out.sort(key=lambda x:-x['score'])
json.dump(out,open('jeloltek.json','w'),ensure_ascii=False)
print(len(out),'candidates')
for x in out[:45]: print(x['score'],x['nev'],'|',x['cim'],'|',x['kotetek_itt'],'|',x['egyeb_forrasok'],'own' if x['sajat_haz'] else '','| ph',x['fotok'],x['fotok_korban'],'N' if x['nevvel_fotón'] else '','|',x['foglalkozas'][:80])
