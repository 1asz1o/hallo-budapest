import json,csv,collections,os,re,sys,math
G='/home/claude/g021/'; U='/mnt/user-data/uploads/AI_BP_TELEFON/'
os.chdir(G); sys.path.insert(0,G)
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from match_names import pb_key
from load_pb import street_key, house_nums
pb=json.load(open('pb.json')); A=json.load(open('links_addr_clean.json')); N=json.load(open('links_names.json'))
raw={}
for l in open('fortepan_hu.jsonl'):
    r=json.loads(l); raw[r['mid'][0]]=r
os.chdir('/home/claude/g024')
J=json.load(open('jeloltek.json'))
J=[x for x in J if x['fotok_korban'] or x['sajat_haz'] or len(x['egyeb_forrasok'])>=2]
# dedupe by key: keep best address per key
seen={};sel=[]
for x in J:
    if x['key'] in seen: continue
    seen[x['key']]=1; sel.append(x)
keys={x['key'] for x in sel}
byk=collections.defaultdict(list)
for r in pb:
    k=pb_key(r['nev'])
    if k in keys: byk[k].append(r)
ph_of=collections.defaultdict(set)
for l in A: ph_of[l['pb_id']].add(l['mid'])
named=collections.defaultdict(set)
for o in N:
    if o['tier'] in 'AB': named[o['key']].add(o['mid'])
def rows(path,delim):
    with open(path,encoding='utf-8-sig') as f:
        yield from csv.DictReader(f,delimiter=delim)
oth=collections.defaultdict(list)
def add(path,delim,col,ev,fmt):
    for r in rows(path,delim):
        k=pb_key(r.get(col) or '')
        if k in keys: oth[k].append({'ev':ev,'t':fmt(r)})
cl=lambda s:re.sub(r'\s+',' ',(s or '')).strip(' ,;')
add(U+'12_ingatlan_cimtar/177_haztulajdonosok_1926.csv',';','tulajdonos_nev',1926,lambda r:f"háztulajdonos: {r['kerulet']}. {cl(r['utca'])} {cl(r['hazszam'])}")
add(U+'12_ingatlan_cimtar/174_hazjegyzek_1931.csv',';','tulajdonos_nev',1931,lambda r:f"háztulajdonos: {r['kerulet']}. {cl(r['utca'])} {cl(r['hazszam'])}")
add(U+'12_ingatlan_cimtar/048_haztulajdonosok_1933.csv',';','tulajdonos_nev',1933,lambda r:f"háztulajdonos: {r['kerulet']}. {cl(r['utca'])} {cl(r['hazszam'])}"+(f" (lakcíme: {cl(r['tulajdonos_lakcim'])})" if r.get('tulajdonos_lakcim') else ''))
add(U+'12_ingatlan_cimtar/173_haztulajdonosok_1938.csv',';','tulajdonos_nev',1938,lambda r:f"háztulajdonos a {r['kerulet']}. kerületben (lakcíme: {cl(r['lak_kerulet'])}. {cl(r['lakcim'])})")
add(U+'12_ingatlan_cimtar/172_ingatlanok_1942.csv',',','tulajdonos_nev',1942,lambda r:f"háztulajdonos: {r['kerulet']}. {cl(r['utca'])} {cl(r['hazszam'])}")
add(U+'19_cegmutato_1921/166_cegmutato_1921_szemelyek.csv',',','szemely',1921,lambda r:f"cégjegyzék: {cl(r['cegnev'])} – {cl(r['szerep'])}")
add(U+'11_adatbazis/052_kozjegyzoi_resztvevok.csv',';','nev',1929,lambda r:f"közjegyzői okirat ({cl(r['okirat_id'])}): {cl(r['foglalkozas'])}, {cl(r['cim_szoveg'])}")
def disp(k,nev):
    s,g=k.split(' ',1)
    m=re.search(r"([A-ZÁÉÍÓÖŐÚÜŰ][\w\-áéíóöőúüű]*\s+"+re.escape(g[:1].upper()+g[1:])+r"[^\s,]*(?:\s+(?:dr\.?|ifj\.?|id\.?|özv\.?))?)",nev,re.I)
    return m.group(1).strip() if m else (s.capitalize()+' '+g.capitalize())
out=[]
for x in sel:
    k=x['key']; ents=sorted(byk[k],key=lambda e:(e['vol'],e['full']))
    st,num=x['cim'].rsplit(' ',1)
    tl=[{'ev':e['vol'],'t':re.sub(r'\s+',' ',e['full'])[:180],'cim':cl((e['utca'] or '')+' '+(e['hsz'] or '')),'itt':street_key(e['mai'] or e['utca'] or '')==street_key(st) and int(num) in e['nums']} for e in ents]
    if x['nev_ritkasag']>2: tl=[t for t in tl if t['itt']]
    phs=set(); ph_itt=set()
    for e in ents:
        phs|=ph_of[e['id']]
        if street_key(e['mai'] or e['utca'] or '')==street_key(st) and int(num) in e['nums']: ph_itt|=ph_of[e['id']]
    vols=[e['vol'] for e in ents]; lo,hi=min(vols),max(vols)
    def prio(m):
        y=(raw[m].get('year') or [None])[0] or 0
        return (0 if m in named[k] else 1, 0 if m in ph_itt else 1, 0 if lo-10<=y<=hi+10 else 1, abs(y-(lo+hi)/2))
    ph=sorted(phs,key=prio)
    fotos=[{'id':m,'ev':(raw[m].get('year') or [None])[0],'d':((raw[m].get('description') or [''])[0])[:220],'a':(raw[m].get('adomanyozo_name') or [''])[0],'nev':m in named[k],'itt':m in ph_itt} for m in ph[:24]]
    e0=[e for e in ents if e['lat']]
    c=None
    itt=[e for e in e0 if street_key(e['mai'] or e['utca'] or '')==street_key(st)]
    if itt or e0: e1=(itt or e0)[0]; c=[round(e1['lon'],5),round(e1['lat'],5)]
    occ=collections.Counter(re.sub(r'^[^,]*,\s*','',re.sub(r'\s+',' ',e['full'])).split('(')[0].strip(' ,.;')[:60] for e in ents if ',' in e['full'] or ' ' in e['full'])
    out.append({'k':k,'nev':disp(k,ents[-1]['nev']),'cim':x['cim'],'c':c,'foglalkozas':x['foglalkozas'].split(' | ')[0][:120],
      'idoszak':[lo,hi],'tl':tl[:40],'mas':sorted(oth.get(k,[]),key=lambda o:o['ev'])[:25] if x['nev_ritkasag']<=2 else [],
      'fotok':fotos,'pont':x['score'],'ritka':x['nev_ritkasag']})
json.dump(out,open('adatlapok.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out),'sheets', os.path.getsize('adatlapok.json')//1024,'KB'); 
for o in out[:6]: print(o['nev'],o['cim'],o['idoszak'],len(o['tl']),len(o['mas']),len(o['fotok']),o['fotok'][0]['ev'] if o['fotok'] else None)
print(sum(1 for o in out if not o['c']),'without coords')
