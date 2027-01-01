# N019i – utcanév-átnézési munkafüzet, 3. változat: Időgép (N018) + kapcsolási és házszám-alapú gépi döntések (N019)
import pandas as pd, numpy as np, json, os
os.chdir('/home/claude/N017')
from rapidfuzz import process, fuzz
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
os.makedirs('/home/claude/N019/out', exist_ok=True)
L = pd.read_pickle('leltar.pkl'); T = pd.read_pickle('torzs.pkl'); G = pd.read_pickle('valtozatok.pkl'); A = pd.read_pickle('alakok.pkl')
O = pd.read_pickle('/home/claude/N016/out_a.pkl')
tk = L[L.forras == 'telefonkonyv'].copy()
mai = O['mai_utca'].where(O['mai_utca'].notna() & (O['mai_utca'].astype(str).str.strip() != ''), None)
tk['mai'] = mai.iloc[tk.index].values
MOD = tk.dropna(subset=['mai']).groupby(['ker', 'kor', 'kt']).mai.agg(lambda s: s.value_counts().index[0])
EV = L.groupby(['ker', 'kor', 'kt']).ev.agg(lambda s: ', '.join(str(x) for x in sorted(set(s))))
HS = T.set_index(['ker', 'kor', 'kt']).hazszamok
GK = set(zip(G.ker, G.kor, G.kt)); T['torzs'] = T.torzs & ~pd.Series([(a, b, c) in GK for a, b, c in zip(T.ker, T.kor, T.kt)], index=T.index)   # törzsből kivett rendszeres OCR-változatok
TZ = T[T.torzs]; nevek = TZ.groupby('kt').alak.first()
def alt_javaslat(alak):
    r = process.extract(alak, list(nevek.values), scorer=fuzz.ratio, limit=2)
    return ' | '.join(f'{n} ({s:.0f})' for n, s, _ in r)
def alakok_str(a):
    if isinstance(a, dict): it = sorted(a.items(), key=lambda x: -x[1])
    elif isinstance(a, (list, tuple, set)): it = [(x, '') for x in a]
    else: return str(a)
    return '; '.join(f'{k} ({v})' if v != '' else str(k) for k, v in list(it)[:6])
NEV = {'nem_illesztheto': 'Nem illeszthető', 'gyenge_hasonlosag': 'Gyenge hasonlóság', 'tobb_jelolt': 'Több jelölt', 'ocr_valoszinu': 'Valószínű OCR-hiba',
       'helynev_nem_utca': 'Helynév, nem utca', 'tul_rovid': 'Túl rövid', 'ocr_biztos': 'Biztos OCR-hiba', 'helyesirasi_valtozat': 'Helyesírási változat',
       'ervenyes_ritka_nev': 'Érvényes ritka név'}
G = G.copy()
G['osztaly_nev'] = G.osztaly.map(NEV)
G['evek'] = [EV.get((r.ker, r.kor, r.kt), '') for r in G.itertuples()]
G['alakok_str'] = G.alakok.map(alakok_str)
G['hazszam_minta'] = [', '.join(map(str, sorted(HS.get((r.ker, r.kor, r.kt), set()))[:12])) for r in G.itertuples()]
G['N016_mai_utca'] = [MOD.get((r.ker, r.kor, r.kt)) for r in G.itertuples()]
G['javaslat_mai_utca'] = [MOD.get((r.ker, r.kor, r.torzs_kulcs)) if isinstance(r.torzs_kulcs, str) else None for r in G.itertuples()]
G['alternativ_javaslat'] = [alt_javaslat(r.alak) if r.osztaly in ('nem_illesztheto', 'gyenge_hasonlosag', 'tobb_jelolt') else '' for r in G.itertuples()]
IG = pd.read_csv('/home/claude/N018/N018_idogep_ellenorzes.csv')
IG = IG.set_index(['Kerület', 'Korszak', 'Leggyakoribb alak'])
IGN = {'kerulet_egyezik': 'név és kerület egyezik', 'kerulet_nelkul': 'név egyezik (tételnek nincs kerülete)', 'mas_kerulet': 'név egyezik, a kapott pont más kerületben',
       'nincs_talalat': 'nincs találat'}
def ig(r, c):
    k = (r.ker if r.ker else np.nan, r.kor, r.alak)
    try: v = IG.loc[k]
    except KeyError:
        try: v = IG.loc[(np.nan, r.kor, r.alak)] if not r.ker else None
        except KeyError: v = None
    if v is None: return None
    if isinstance(v, pd.DataFrame): v = v.iloc[0]
    return v[c]
G['idogep_ell'] = [IGN.get(ig(r, 'idogep_ellenorzes'), None) for r in G.itertuples()]
G['idogep_nev'] = [ig(r, 'idogep_nev') for r in G.itertuples()]
G['idogep_evek'] = [ig(r, 'idogep_evek') for r in G.itertuples()]
OK = G.idogep_ell.eq('név és kerület egyezik')
G.loc[OK, 'osztaly'] = 'ervenyes_idogep'; G.loc[OK, 'torzsnev'] = G.loc[OK, 'idogep_nev']
NEV['ervenyes_idogep'] = 'Érvényes név (Időgép)'
G['osztaly_nev'] = G.osztaly.map(NEV)
print('Időgép alapján érvényes:', int(OK.sum()), int(G.loc[OK, 'tetel'].sum()))
FD = pd.read_pickle('/home/claude/N019/N019_csoport_dontes.pkl').set_index(['ker', 'kor', 'kt'])
G['gepi_dontes'] = [FD.dontes.get((a, b, c)) for a, b, c in zip(G.ker, G.kor, G.kt)]
G['gepi_javaslat'] = [FD.cel_nev.get((a, b, c)) for a, b, c in zip(G.ker, G.kor, G.kt)]
G['gepi_modszer'] = [FD.modszer.get((a, b, c)) for a, b, c in zip(G.ker, G.kor, G.kt)]
AU = G.gepi_dontes.eq('automatikus')
G.loc[AU, 'osztaly'] = 'kapcsolas_auto'; G.loc[AU, 'torzsnev'] = G.loc[AU, 'gepi_javaslat']
NEV['kapcsolas_auto'] = 'Gépi döntés (kapcsolás / házszám)'
G['osztaly_nev'] = G.osztaly.map(NEV)
print('N019 automatikus:', int(AU.sum()), int(G.loc[AU, 'tetel'].sum()))
cols = ['osztaly_nev', 'ker', 'kor', 'alak', 'alakok_str', 'evek', 'tetel', 'tk_tetel', 'hj_jegyzekek', 'hazszam_minta', 'torzsnev', 'hasonlosag',
        'szerk_tavolsag', 'hazszam_atfedes', 'jelolt_helye', 'alternativ_javaslat', 'N016_mai_utca', 'javaslat_mai_utca', 'idogep_ell', 'idogep_nev', 'idogep_evek', 'gepi_dontes', 'gepi_javaslat', 'gepi_modszer']
fej = ['Osztály', 'Kerület', 'Korszak', 'Leggyakoribb alak', 'Nyers alakok (db)', 'Évek', 'Tétel', 'Telefonkönyvi tétel', 'Házjegyzékek száma',
       'Házszámok (minta)', 'Javasolt törzsnév', 'Hasonlóság', 'Szerk. távolság', 'Házszám-átfedés', 'Jelölt helye', 'Más jelöltek (városi)',
       'Eddigi (N016) mai utca', 'Javaslat mai utcája', 'Időgép-ellenőrzés', 'Időgép-név', 'Időgép-évek', 'Gépi döntés', 'Gépi javaslat', 'Módszer']
DONT = ['Döntés', 'Helyes alak', 'Megjegyzés']
ELL = ['nem_illesztheto', 'gyenge_hasonlosag', 'tobb_jelolt', 'ocr_valoszinu', 'helynev_nem_utca', 'tul_rovid']
RANG = {'javaslat': 0, 'ütköző jelöltek': 1, 'javaslat (csak hasonlóság)': 2, 'nincs jelölt': 3}
E1 = G[G.osztaly.isin(ELL)].assign(_r=lambda d: d.gepi_dontes.map(RANG).fillna(3)).sort_values(['_r', 'tetel'], ascending=[True, False])
E2 = G[~G.osztaly.isin(ELL)].sort_values(['osztaly', 'tetel'], ascending=[True, False])
TL = T[T.torzs | T.get('torzsbol_kivett', False)].copy() if 'torzsbol_kivett' in T else T[T.torzs].copy()
TL = T[T.torzs].copy()
TL['alakok_str'] = TL.alakok.map(alakok_str); TL['evek'] = [EV.get((r.ker, r.kor, r.kt), '') for r in TL.itertuples()]
TL['N016_mai_utca'] = [MOD.get((r.ker, r.kor, r.kt)) for r in TL.itertuples()]
TL = TL.sort_values(['ker', 'kor', 'alak'])
tcols = ['ker', 'kor', 'alak', 'alakok_str', 'evek', 'tetel', 'tk_kotetek', 'tk_tetel', 'hj_jegyzekek', 'jel_hazjegyzek', 'jel_telefonkonyv', 'jel_osm', 'jel_idogep', 'N016_mai_utca']
tfej = ['Kerület', 'Korszak', 'Törzsnév', 'Nyers alakok (db)', 'Évek', 'Tétel', 'Telefonkönyv-kötetek', 'Telefonkönyvi tétel', 'Házjegyzékek', 'Jel: házjegyzék', 'Jel: telefonkönyv', 'Jel: OSM', 'Jel: Időgép', 'Eddigi (N016) mai utca']
oszt = dict(zip(zip(G.ker, G.kor, G.kt), G.osztaly_nev)); tor = dict(zip(zip(G.ker, G.kor, G.kt), G.torzsnev))
A = A.copy(); A['osztaly'] = [oszt.get((r.ker, r.kor, r.kt), 'Törzsnév') for r in A.itertuples()]
A['torzsnev'] = [tor.get((r.ker, r.kor, r.kt)) for r in A.itertuples()]
A = A.sort_values(['ker', 'kor', 'kt', 'tetel'], ascending=[True, True, True, False])
acols = ['ker', 'kor', 'alak', 'tetel', 'evek', 'forrasok', 'kt', 'osztaly', 'torzsnev']
afej = ['Kerület', 'Korszak', 'Nyers alak', 'Tétel', 'Évek', 'Források', 'Kulcs', 'Osztály', 'Javasolt törzsnév']
V = pd.read_csv('N017_fuggetlen_ellenorzes.csv')
S = G.groupby('osztaly').agg(csoport=('tetel', 'size'), tetel=('tetel', 'sum')).reindex(list(NEV)).dropna().reset_index()
# --- CSV-k
E1[cols].set_axis(fej, axis=1).assign(**{d: '' for d in DONT}).to_csv('/home/claude/N019/out/N019_ellenorzendo.csv', index=False, encoding='utf-8-sig')
E2[cols].set_axis(fej, axis=1).assign(**{d: '' for d in DONT}).to_csv('/home/claude/N019/out/N019_automatikus.csv', index=False, encoding='utf-8-sig')
TL[tcols].set_axis(tfej, axis=1).to_csv('/home/claude/N019/out/N019_torzslista.csv', index=False, encoding='utf-8-sig')
A[acols].set_axis(afej, axis=1).to_csv('/home/claude/N019/out/N019_nyers_alakok.csv', index=False, encoding='utf-8-sig')
# --- xlsx
F = Font(name='Arial', size=10); FB = Font(name='Arial', size=10, bold=True); FH = Font(name='Arial', size=10, bold=True, color='FFFFFF')
HF = PatternFill('solid', fgColor='305496'); YF = PatternFill('solid', fgColor='FFFF00'); EXF = PatternFill('solid', fgColor='E2EFDA')
wb = Workbook(); ws = wb.active; ws.title = 'Útmutató'
sor = [('Utcanév-változatok átnézése – 3. változat (N019)', FB), ('© Ferenczi László, CC BY 4.0 · PRIMUS/24/SSH/012', F), ('', F),
       ('Mit tartalmaz', FB),
       ('Minden utcanév-alak a telefonkönyvekből (1906–1950) és a négy házjegyzékből (1926, 1931, 1933, 1942), kerület és korszak szerint csoportosítva.', F),
       ('Egy sor = egy (kerület, korszak, normalizált kulcs) csoport; a „Nyers alakok” oszlop mutatja, milyen írásmódok tartoznak bele.', F), ('', F),
       ('Lapok', FB),
       ('Ellenőrizendő – a gépi besorolás bizonytalan (3. változat: az Időgéppel igazolt és a kapcsolással/házszámmal gépileg eldöntött csoportok már az Automatikus lapon vannak; sorrend: erős gépi javaslat → ütköző jelöltek → csak hasonlósági javaslat → nincs jelölt, ezeken belül tételszám szerint); tételszám szerint csökkenő sorrendben (a legtöbb címet érintő elöl).', F),
       ('Automatikus – a gép elfogadta (biztos OCR-hiba, helyesírási változat, érvényes ritka név, Időgép szerint érvényes név); szúrópróbára.', F),
       ('Törzslista – a független jelek alapján érvényesnek tekintett utcanevek.', F),
       ('Nyers alakok – minden egyes írásmód, a csoportjával és a javasolt törzsnévvel.', F),
       ('Osztályok – az osztályok mérete; Ellenőrzés – egyezés a korábbi (N016) mai-utca-azonosítással.', F), ('', F),
       ('Kitöltendő oszlopok (sárga fejléc)', FB),
       ('Döntés: OK = a javasolt törzsnév helyes · MÁS = más utca (írja a Helyes alak oszlopba) · ÉRVÉNYES = önálló, létező utcanév · NEM UTCA = helynév/intézmény · TÖRÖL = olvashatatlan szemét · ? = nem eldönthető', F),
       ('Helyes alak: csak MÁS vagy ÉRVÉNYES döntésnél, a kor szerinti hivatalos írásmóddal (pl. „Rákóczi út”).', F),
       ('Megjegyzés: szabad szöveg (forrás, pl. Időgép, házjegyzék oldal).', F), ('', F),
       ('Példasor (zöld) az Ellenőrizendő lap 2. sorában: a kitöltés formáját mutatja, a feldolgozás figyelmen kívül hagyja.', F), ('', F),
       ('Oszlopok', FB),
       ('Hasonlóság: 0–100 betű- és OCR-váz szerinti egyezés · Szerk. távolság: hány betű módosításával lesz azonos · Házszám-átfedés: a változat házszámainak hányada, amely a törzsnévnél is előfordul.', F),
       ('Jelölt helye: azonos kerület / szomszéd korszak / kerületjel nélkül városi / más kerület – a nem azonos kerületi jelölt mindig ellenőrizendő.', F),
       ('Más jelöltek (városi): a két legközelebbi törzsnév az egész városból, zárójelben a hasonlóság.', F),
       ('Időgép-ellenőrzés: a név a Budapest Időgépben megvan-e, és a kapott pont a tétel korabeli kerületébe esik-e (~250 m tűréssel). „Más kerületben”: az Időgép csak egy pontot adott vissza, így ez nem cáfolat.', F),
       ('Gépi döntés: automatikus / javaslat (egy független kapcsolás is támogatja) / javaslat (csak hasonlóság) / ütköző jelöltek / nincs jelölt. Módszer: kapcsolás (azonos hívószám+házszám vagy előfizető+házszám más kötetben; tulajdonos+házszám vagy betűrendi hely a házjegyzékekben), hasonlóság + házszám.', F),
       ('Eddigi (N016) mai utca: amihez a jelenlegi adatbázis a csoport címeit kötötte; ha eltér a „Javaslat mai utcája” oszloptól, a két azonosítás egyike hibás.', F)]
for i, (t, f) in enumerate(sor, 1): c = ws.cell(i, 1, t); c.font = f
ws.column_dimensions['A'].width = 160
def lap(nev, df, fej_, sorrend, dontes=True, pelda=False):
    w = wb.create_sheet(nev); hh = fej_ + (DONT if dontes else [])
    for j, h in enumerate(hh, 1):
        c = w.cell(1, j, h); c.font = FH if h not in DONT else FB; c.fill = YF if h in DONT else HF; c.alignment = Alignment(wrap_text=True, vertical='top')
    r0 = 2
    if pelda:
        ex = ['Gyenge hasonlóság', 'VII', '1930_1949', 'Rázóezi-út', 'Rázóezi-út (1)', '1936', 1, 1, 0, '45', 'Rákóczi-út', 74.9, 2, 1.0, 'azonos_kerulet', '', 'Rákóczi út', 'Rákóczi út', 'MÁS', 'Rákóczi út', 'PÉLDA – nem adat']
        for j, v in enumerate(ex, 1): c = w.cell(2, j, v); c.font = F; c.fill = EXF
        r0 = 3
    for i, row in enumerate(df[sorrend].itertuples(index=False), r0):
        for j, v in enumerate(row, 1):
            if v is None or (isinstance(v, float) and np.isnan(v)): continue
            if isinstance(v, (np.integer,)): v = int(v)
            if isinstance(v, (np.floating,)): v = float(v)
            if isinstance(v, (np.bool_, bool)): v = 'igen' if v else ''
            w.cell(i, j, v).font = F
    for j, h in enumerate(hh, 1): w.column_dimensions[get_column_letter(j)].width = 34 if h in ('Nyers alakok (db)', 'Más jelöltek (városi)', 'Megjegyzés') else (22 if len(h) > 10 or h in ('Leggyakoribb alak', 'Törzsnév', 'Nyers alak') else 11)
    w.freeze_panes = 'E2' if dontes else 'D2'; w.auto_filter.ref = w.dimensions
lap('Ellenőrizendő', E1, fej, cols, True, True)
lap('Automatikus', E2, fej, cols, True)
lap('Törzslista', TL, tfej, tcols, False)
lap('Nyers alakok', A, afej, acols, False)
w = wb.create_sheet('Osztályok')
for j, h in enumerate(['Osztály', 'Csoport', 'Tétel', 'Tétel %'], 1): c = w.cell(1, j, h); c.font = FH; c.fill = HF
for i, r in enumerate(S.itertuples(), 2):
    w.cell(i, 1, NEV[r.osztaly]).font = F; w.cell(i, 2, int(r.csoport)).font = F; w.cell(i, 3, int(r.tetel)).font = F
    c = w.cell(i, 4, f'=C{i}/SUM($C$2:$C${len(S)+1})'); c.font = F; c.number_format = '0.0%'
n = len(S) + 2; w.cell(n, 1, 'Összes nem-törzs tétel').font = FB; c = w.cell(n, 3, f'=SUM(C2:C{n-1})'); c.font = FB
w.cell(n + 1, 1, 'Törzsnévhez tartozó tétel').font = F; w.cell(n + 1, 3, int(T[T.torzs].tetel.sum())).font = F
w.cell(n + 2, 1, 'Forrás: N017a/N017b futás (leltar.pkl, valtozatok.pkl).').font = F
for col, wd in zip('ABCD', (34, 12, 12, 10)): w.column_dimensions[col].width = wd
w = wb.create_sheet('Ellenőrzés')
h = ['Osztály', 'Csoport (mindkét oldalon van N016 mai utca)', 'Egyezik csoport %', 'Tétel', 'Egyezik tétel %']
for j, x in enumerate(h, 1): c = w.cell(1, j, x); c.font = FH; c.fill = HF
for i, r in enumerate(V[V.osztaly != 'ervenyes_ritka_nev'].itertuples(), 2):
    for j, v in enumerate([NEV[r.osztaly], int(r.csoport), float(r[3]), int(r.tetel), float(r[5])], 1): w.cell(i, j, v).font = F
w.cell(i + 2, 1, 'Mérés: a változat-csoport és a javasolt törzsnév címeinek N016 szerinti leggyakoribb mai utcája megegyezik-e (azonos kerület és korszak).').font = F
w.cell(i + 3, 1, 'Alsó becslés: az N016 azonosítás maga is tévedhet; a legnagyobb eltérések többségében az N016 a hibás (pl. Rákóosi-út → Rákosi út helyett Rákóczi út).').font = F
for col, wd in zip('ABCDE', (30, 22, 16, 10, 16)): w.column_dimensions[col].width = wd
wb.save('/home/claude/N019/out/N019_utcanev_atnezes_v3.xlsx')
print('ellenőrizendő', len(E1), E1.tetel.sum(), '| automatikus', len(E2), E2.tetel.sum(), '| törzs', len(TL), '| nyers', len(A))
print(E1.groupby('osztaly').tetel.agg(['size', 'sum']))
# tételszám-eloszlás az ellenőrizendőben: hány sor fedi a tételek 80%-át
cs = E1.tetel.cumsum() / E1.tetel.sum(); print('80% tétel ennyi sorban:', int((cs < .8).sum()) + 1, '| 1 tételes sorok:', int((E1.tetel == 1).sum()))
json.dump({'osztalyok': S.to_dict('records'), 'ell_sor': len(E1), 'ell_tetel': int(E1.tetel.sum()), 'auto_sor': len(E2), 'auto_tetel': int(E2.tetel.sum()),
           'torzs_sor': len(TL), 'torzs_tetel': int(T[T.torzs].tetel.sum()), 'nyers': len(A), 'sor80': int((cs < .8).sum()) + 1,
           'egytetelu': int((E1.tetel == 1).sum())}, open('/home/claude/N019/N019_stat.json', 'w'), ensure_ascii=False, default=int)
