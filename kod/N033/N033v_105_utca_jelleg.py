# N033v – a 105-ös utcajelleg újraszámolása a végleges, ellenőrzött telefonkönyvi helyeken.
# A 105 logikája változatlan; a nem 1929-es kötetek tételei eddig a kötetenkénti geokódolt tételtáblákból (tetelek_Y_geo.json) jöttek,
# most az N016 rekordtáblából (név, szakasz) és a végleges, ellenőrzött helyből (N033n: V_ellenorzott – hely, mai utcanév, pontosság).
# Feltétel ugyanaz: budapesti szakasz, van hely és mai utcanév, házszámpontos hely. 1929: a honlapi pontfájl (utcaréteg „mai” mezője), mint eddig.
import pandas as pd
src=open('/mnt/user-data/uploads/AI_BP_TELEFON/03_kod/105_utca_jelleg.py').read()
src=src.replace("D = '/home/claude/work/site/data/'","D = '/home/claude/N033/w/site/data/'")
src=src.replace("exec(open('/home/claude/w06/069_agazat_1906.py')","exec(open('/home/claude/N033/w/w06/069_agazat_1906.py')")
old="""        for t in json.load(open(GEO[ev])):
            if t.get('szakasz', 'budapest') != 'budapest' or not t.get('lat') or not t.get('mai_utca') or t.get('geo_pontossag') != 'hazszam': continue
            x, y = F(t['lon'], t['lat']); out.append((t['mai_utca'], x, y, kat(besorol(t['teljes_nev'])[0])))"""
new="""        m = (_A.ev == ev).values
        for sz, la, lo, mai, pt, nev in zip(_A.szakasz[m], _V.lat[m], _V.lon[m], _V.mai_utca[m], _V.pontossag[m], _A.nev[m]):
            if sz != 'budapest' or la != la or not isinstance(mai, str) or not mai or pt != 'hazszam': continue
            x, y = F(lo, la); out.append((mai, x, y, kat(besorol(nev if isinstance(nev, str) else '')[0])))"""
assert old in src; src=src.replace(old,new)
src=src.replace("REK = {}","_A = pd.read_pickle('/home/claude/N016/out_a.pkl'); _V = pd.read_pickle('/home/claude/N033/V_ellenorzott.pkl')\nREK = {}",1)
old_ev="EVEK = [1906, 1917, 1929, 1936, 1948, 1949, 1950]"
assert old_ev in src
src=src.replace(old_ev,"EVEK = [1906, 1917, 1929, 1936, 1945, 1946, 1947, 1948, 1949, 1950]   # a honlapi változat (196 után) az 1945–47-es kötetekkel")
exec(compile(src,'105_utca_jelleg (N033v)','exec'))
