# 130 – a Zenodo-rekord (2. szint: kutatási adatkészlet) összeállítása
# Tartalom: honlap (HU/EN/FR/DE + data/img/docs/vendor), kötetenkénti CSV-k (térképi tételek mai címmel; teljes tételtáblák a térképre
# nem került tételekkel), szaknévsor 1929, konkordanciák, kód, licencek, README, CITATION.cff, FOLYAMAT.md.
# NEM kerül bele: forrás-PDF, nyers OCR, közjegyzői és ingatlan-címtári tételes (személyhez köthető) adat, hálózati nyersadat, munkanapló.
import json, csv, os, re, shutil, sys, collections
DOI = sys.argv[1]
OUT = '/home/claude/work/zenodo/hallo-budapest-1.0.0'
SITE = '/home/claude/work/site'
OD = '/mnt/user-data/outputs/AI_BP_TELEFON'
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
# 1) honlap
shutil.copytree(SITE, OUT + '/honlap', ignore=shutil.ignore_patterns('__pycache__', '*.bak', '*.tmp'))
# 2) térképi tételek kötetenként (a honlap adataiból, mai címmel)
os.makedirs(OUT + '/tablak')
U = {f['properties']['id']: f['properties'] for f in json.load(open(SITE + '/data/utcak_1929.json'))['features']}
stat = {}
for ev in (1906, 1917, 1929, 1936, 1948, 1949, 1950):
    E = json.load(open(SITE + f'/data/elofizetok_{ev}.json')); AG = E['agazatok']
    with open(OUT + f'/tablak/terkepi_tetelek_{ev}.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['tetel_id', 'kotet', 'nev', 'jelleg', 'cim_korabeli', 'hivoszam', 'agazat', 'rovatok_vagy_becsles', 'hazszampontos',
                    'lon', 'lat', 'utcaszakasz_1929_id', 'utca_1929', 'utca_mai', 'cim_mai'])
        for t in E['tetelek']:
            u = U.get(t[10]) if t[10] is not None and t[10] >= 0 else None
            h = re.search(r'(\d+(?:[/–-]\d+)?)', t[4] or '')
            w.writerow([t[9], ev, t[2], t[3], t[4], t[5], AG[t[6]] if isinstance(t[6], int) and 0 <= t[6] < len(AG) else '', t[7], t[8],
                        t[0], t[1], t[10] if u else '', u['nev'] if u else '', u['mai'] if u else '', (u['mai'] + (' ' + h.group(1) if h else '')) if u else ''])
    stat[ev] = len(E['tetelek'])
# 3) teljes tételtáblák (minden tétel, a térképre nem került is), a javított geokódolt állapotból
MEZ = ['id', 'oldal', 'hasab', 'teljes_nev', 'nev', 'kerulet', 'cim', 'utca', 'hsz', 'szam', 'lakas', 'telepules', 'tipus',
       'utca_jav', 'utca_jav_mod', 'cim_jav', 'mai_utca', 'geo_pontossag', 'geo_modszer', 'lat', 'lon', 'kerulet_geo']
for k, ev in (('06', 1906), ('17', 1917), ('36', 1936), ('48', 1948), ('49', 1949), ('50', 1950)):
    g = json.load(open(f'/home/claude/w{k}/tetelek_19{k}_geo.json'))
    with open(OUT + f'/tablak/teljes_tetelek_{ev}.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';'); w.writerow(MEZ)
        for x in g: w.writerow([x.get(m, '') if x.get(m) is not None else '' for m in MEZ])
    stat[f'teljes_{ev}'] = len(g)
# 1929: a 037-es teljes tábla (a betűrendes rész minden tétele, szaknévsori összekötéssel)
src = OD + '/07_szaknevsor/037_BPTEL_1929-05_tetelek_v27_agazattal.csv'
KEEP = ['id', 'page', 'col', 'type', 'nev', 'jelleg', 'lakas', 'telepules', 'kerulet', 'utca', 'hazszam', 'elofizeto_tipus', 'dr',
        'nyilv_allomas', 'mellekallomas', 'kozpont', 'szam', 'tovabbi_szam', 'raw', 'forras', 'geo_lat', 'geo_lon', 'geo_pontossag',
        'geo_mai_utca', 'geo_modszer', 'szak_rovatok', 'szak_agazatok', 'szak_fo_agazat']
with open(src, encoding='utf-8-sig') as fi, open(OUT + '/tablak/teljes_tetelek_1929.csv', 'w', newline='', encoding='utf-8-sig') as fo:
    r = csv.DictReader(fi, delimiter=';'); w = csv.writer(fo, delimiter=';'); w.writerow(KEEP); n = 0
    for row in r: w.writerow([row.get(m, '') for m in KEEP]); n += 1
stat['teljes_1929'] = n
# 4) szaknévsor 1929
os.makedirs(OUT + '/szaknevsor_1929')
for fn in ('037_BPTEL_1929_szaknevsor_rovatok.csv', '037_BPTEL_1929_szaknevsor_tetelek.csv', '038_BPTEL_1929_cellatipusok_500m.csv'):
    shutil.copy(OD + '/07_szaknevsor/' + fn, OUT + '/szaknevsor_1929/' + fn)
# 5) konkordanciák és javítótáblák
os.makedirs(OUT + '/konkordancia')
for p in ['/home/claude/work/code/102_kezi_javitasok.csv', '/home/claude/work/code/109_konkordancia.json', '/tmp/107_szotar.json'] + \
         [f'/tmp/102/102_utcanev_javitas_{e}.csv' for e in (1906, 1917, 1936, 1948, 1949, 1950)]:
    shutil.copy(p, OUT + '/konkordancia/' + os.path.basename(p).replace('/tmp/', '').replace('107_szotar', '107_nyelvi_javito_szotar'))
# 6) kód (a munkakönyvtár kódja; adat nélkül)
shutil.copytree(OD + '/03_kod', OUT + '/kod', ignore=shutil.ignore_patterns('__pycache__', '*.json.gz', '*.zip'))
for extra in ('106_szoveg_utcanev.py', '107_nyelvi_javitas.py', '108_utca_hozzarendeles.py', '109_atnevezett_utcak.py', '130_zenodo_csomag.py'):
    shutil.copy('/home/claude/work/code/' + extra, OUT + '/kod/' + extra)
# 7) leírások, licencek
R = '/home/claude/work/repo/hallo-budapest'
for fn in ('LICENSE', 'LICENSE-DATA.md', 'FOLYAMAT.md'): shutil.copy(R + '/' + fn, OUT + '/' + fn)
json.dump(stat, open(OUT + '/tablak/tetelszamok.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(stat, ensure_ascii=False))
