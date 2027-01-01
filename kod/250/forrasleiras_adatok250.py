# 250 (a 249-es építő módosítva: új kapcsolási számok, öt új lapkivágat) – forrásleírások: kötetenkénti paraméterek négy nyelven.
# Szövegforrás: 249_honlap_szovegkivonat.json (az élő oldal Források és Technikatörténet fülének szövege, 1798626250-1cc4),
#   ahonnan a mondatok szó szerint jönnek (a belső munkaszámok nélkül).
# Számforrás: az élő adatfájlok (data/elofizetok_EV.json: tételszám, házszámpontos mező), 248_ipar_adatlepcsok.json
#   (szaknévsori lépcsők), a Háztulajdon fül forrásblokkja és fejlécei, a Bűnös város fejlécei.
# A Források fül ismert hibás számait (249-es hibalista 2., 16., 17., 18. tétel) nem vesszük át.
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
KV = json.load(open(os.path.join(HERE, '249_honlap_szovegkivonat.json'), encoding='utf-8'))
LANGS = ['hu', 'en', 'de', 'fr']

LAB = {
 'hu': dict(cim='Eredeti cím', eler='Elérés', old='Oldalak', tetel='Egy tétel', feld='Feldolgozás', db='Kinyert tételek', terk='Térképen', kapcs='Kapcsolás', korl='Korlát', kep='Kivágat', head='A források és összekapcsolásuk – honnan származik ez az adat?', sub='A kötetek: lapkivágat és adatok', intro='Kötetenként egy jellemző oldalrészlet és a kinyert adat leírása. Egy kötetre kattintva nyílik meg; a kivágat kattintásra nagyítható.', betolt='kivágat betöltése…'),
 'en': dict(cim='Original title', eler='Access', old='Pages', tetel='One entry', feld='Processing', db='Entries extracted', terk='On the map', kapcs='Linking', korl='Limitation', kep='Excerpt', head='Sources and how they are linked – where do these data come from?', sub='The volumes: page excerpts and data', intro='For each volume a typical page excerpt and a description of the data extracted. Click a volume to open it; click the excerpt to enlarge it.', betolt='loading excerpt…'),
 'de': dict(cim='Originaltitel', eler='Zugang', old='Seiten', tetel='Ein Eintrag', feld='Verarbeitung', db='Erfasste Einträge', terk='Auf der Karte', kapcs='Verknüpfung', korl='Grenze', kep='Ausschnitt', head='Die Quellen und ihre Verknüpfung – woher stammen diese Daten?', sub='Die Bände: Seitenausschnitte und Daten', intro='Je Band ein typischer Seitenausschnitt und eine Beschreibung der erfassten Daten. Ein Klick auf einen Band öffnet ihn; der Ausschnitt lässt sich per Klick vergrößern.', betolt='Ausschnitt wird geladen…'),
 'fr': dict(cim='Titre original', eler='Accès', old='Pages', tetel='Une entrée', feld='Traitement', db='Entrées extraites', terk='Sur la carte', kapcs='Liaison', korl='Limite', kep='Extrait', head='Les sources et leur mise en relation – d’où viennent ces données ?', sub='Les volumes : extraits de page et données', intro='Pour chaque volume, un extrait de page caractéristique et la description des données extraites. Cliquez sur un volume pour l’ouvrir ; cliquez sur l’extrait pour l’agrandir.', betolt='chargement de l’extrait…'),
}

def strip_ids(s):  # belső munkaszámok ki (pl. „; 177)”, „(107; …”)
    s = re.sub(r'\s*;\s*\d{3}\)', ')', s); s = re.sub(r'\((\d{3});\s*', '(', s); s = re.sub(r'\s*\(\d{3}\)', '', s)
    s = re.sub(r'\s*\((?:estimation|becslés|Schätzung|estimate)\s*;\s*\d{3}\)', '', s)
    return s

def nfix(s, lang):  # ezres tagolás nyelv szerint
    if lang == 'de': return re.sub(r'(?<=\d)[ \u00a0](?=\d{3}\b)', '.', s)
    if lang == 'en': return re.sub(r'(?<=\d)[ \u00a0](?=\d{3}\b)', ',', s)
    return re.sub(r'(?<=\d) (?=\d{3}\b)', '\u00a0', s)

def n(x, lang): return nfix(f'{x:,}'.replace(',', ' '), lang)
def pc(num, den, lang):
    v = int(num * 100 / den + 0.5)
    return f'{v}%' if lang in ('hu', 'en') else f'{v}\u00a0%'
def pcv(v, lang): return f'{v}%' if lang in ('hu', 'en') else f'{v}\u00a0%'

S = {L: KV[L]['forrasok'] for L in LANGS}
TB = {L: KV[L]['telefonkonyv_tabla'] for L in LANGS}
NF = {L: KV[L]['szamformak'] for L in LANGS}
POT = {L: KV[L]['potfuzet_mondat'] for L in LANGS}

def dd(L, key): return strip_ids(S[L][key][1])
def sent(s, i):  # i. mondat
    p = re.split(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÖŐÚÜŰ])', s); return p[i] if i < len(p) else ''

# ---------- telefonkönyvek ----------
EVSZ = [1906, 1917, 1929, 1936, 1945, 1946, 1947, 1948, 1949, 1950]
# élő adat (data/elofizetok_EV.json): tételszám és a hazszampontos mező összege
MAP = {1906: (9132, 6751), 1917: (19087, 15380), 1929: (37484, 35588), 1936: (33297, 27396), 1945: (6998, 6042),
       1946: (11308, 9618), 1947: (17752, 15059), 1948: (22768, 17751), 1949: (26163, 20860), 1950: (38351, 32266)}
BUD = {1906: 9857, 1917: 21711, 1936: 35191, 1945: 7250, 1946: 11795, 1947: 18480, 1948: 24767, 1949: 28118, 1950: 40814}
# 250: térképi előfizető, ágazat a szaknévsori rovatból (a szaknévsor–betűrendes kapcsolás újrafuttatása után)
AGSZ = {1917: 10812, 1929: 20336, 1936: 9496, 1947: 3852, 1948: 3033, 1949: 2639}
TITLE = {1906: ('Távbeszélő hálózatok előfizetőinek és nyilvános állomásainak betűrendes névsora 1906. november', 'Hungaricana'),
         1917: ('A budapesti és a környékbeli távbeszélő-hálózatok … névsora 1917', 'Hungaricana'),
         1929: ('Budapest és környékének távbeszélő betürendes- és szaknévsora 1929. május', 'FSZEK BEA'),
         1936: ('Budapest és környékének betürendes távbeszélő névsora 1936. május', 'FSZEK BEA'),
         1948: ('A budapesti egységes hálózat (Budapest és környéke) betűrendes távbeszélőnévsora 1948 március', 'FSZEK BEA'),
         1949: ('Budapesti távbeszélőnévsor 1949. december', 'FSZEK BEA'),
         1950: ('Budapesti Távbeszélőnévsor 1950. december', 'FSZEK BEA')}
NFKEY = {1906: '1906', 1917: '1917', 1929: '1929', 1936: '1936', 1945: '1945–1946', 1946: '1945–1946', 1947: '1947–1950', 1948: '1947–1950', 1949: '1947–1950', 1950: '1947–1950'}
W = {
 'tt': {'hu': 'Telefonkönyv, {e} – betűrendes névsor', 'en': 'Telephone directory, {e} – alphabetical list', 'de': 'Telefonbuch, {e} – alphabetisches Verzeichnis', 'fr': 'Annuaire téléphonique, {e} – liste alphabétique'},
 'hiv': {'hu': 'Hívószám: {f} (pl. {x}).', 'en': 'Number: {f} (e.g. {x}).', 'de': 'Rufnummer: {f} (z. B. {x}).', 'fr': 'Numéro : {f} (p. ex. {x}).'},
 'db': {'hu': '{a} budapesti tétel', 'en': '{a} Budapest entries', 'de': '{a} Budapester Einträge', 'fr': '{a} entrées pour Budapest'},
 'terk': {'hu': '{a} előfizető ({r} a kinyert tételekből); ebből házszám pontosságú hely: {p}', 'en': '{a} subscribers ({r} of the entries extracted); located to the house number: {p}', 'de': '{a} Teilnehmer ({r} der erfassten Einträge); davon hausnummerngenau verortet: {p}', 'fr': '{a} abonnés ({r} des entrées extraites) ; localisés au numéro : {p}'},
 'terk0': {'hu': '{a} előfizető; ebből házszám pontosságú hely: {p}', 'en': '{a} subscribers; located to the house number: {p}', 'de': '{a} Teilnehmer; davon hausnummerngenau verortet: {p}', 'fr': '{a} abonnés ; localisés au numéro : {p}'},
 'kapcs': {'hu': 'a térképi előfizetők közül {a} ({p}) ágazata a szaknévsori rovatból (kötés hívószám és név alapján); a többinél a foglalkozásból vagy a cégnévből becsült', 'en': 'of the mapped subscribers, {a} ({p}) take their sector from the classified-directory heading (linked by telephone number and name); for the rest it is estimated from the occupation or firm name', 'de': 'von den kartierten Teilnehmern erhalten {a} ({p}) ihre Branche aus der Rubrik des Branchenverzeichnisses (Verknüpfung über Rufnummer und Name); bei den übrigen ist sie aus Beruf oder Firmenname geschätzt', 'fr': 'parmi les abonnés cartographiés, {a} ({p}) tiennent leur secteur de la rubrique de l’annuaire professionnel (liaison par numéro et nom) ; pour les autres, il est estimé d’après la profession ou la raison sociale'},
 'noszak': {'hu': 'szaknévsor nincs: az ágazat a foglalkozásból vagy a cégnévből becsült', 'en': 'no classified directory: the sector is estimated from the occupation or firm name', 'de': 'kein Branchenverzeichnis: die Branche ist aus Beruf oder Firmenname geschätzt', 'fr': 'pas d’annuaire professionnel : le secteur est estimé d’après la profession ou la raison sociale'},
 'kep': {'hu': 'a digitalizált kötet {p}. PDF-oldala{m}, felső rész', 'en': 'PDF page {p} of the digitised volume{m}, upper part', 'de': 'PDF-Seite {p} des digitalisierten Bandes{m}, oberer Teil', 'fr': 'page PDF {p} du volume numérisé{m}, partie supérieure'},
 'nyom': {'hu': ' (nyomtatott oldalszám: {m})', 'en': ' (printed page {m})', 'de': ' (gedruckte Seite {m})', 'fr': ' (page imprimée {m})'},
}
CROP = {'t1906': (201, 201), 't1917': (251, 251), 's1917': (701, 125), 't1929': (200, 168), 's1929': (650, 620), 't1936': (200, 178),
        's1936': (500, 88), 'c1941': (40, 34), 't1945': (50, 42), 'p1945': (60, None), 'p1946': (30, 24), 't1947': (120, 94), 's1947': (300, 72),
        't1948': (150, 122), 's1948': (450, 118), 't1949': (200, 156), 's1949': (450, 78), 't1950': (300, 250), 'i1933': (300, 250),
        # 250: háztulajdonosi címtárak és Cégmutató (PDF-oldal, nyomtatott oldalszám)
        'i1926': (101, None), 'i1931': (61, 50), 'i1938': (61, 59), 'i1942': (101, 91), 'cm1921': (301, None)}
def kep(k, L):
    p, m = CROP[k]; return W['kep'][L].format(p=p, m=W['nyom'][L].format(m=m) if m else '')

def fields_sentence(L):  # „név, foglalkozás vagy cégjelleg, cím, hívószám. Egy előfizetőnek több állomása is lehet (…).”
    s = S[L]['1_p']; a = s.find(':') + 1
    b = min(i for i in [s.find(x) for x in ('Minden évfolyam', 'Each volume', 'Jeder Jahrgang', 'Chaque volume')] if i > 0)
    return s[a:b].strip()

def proc_common(L, meth=''):  # a Források fül közös feldolgozási mondatából: tételbontás + geokódolás
    parts = [p.strip() for p in dd(L, '1_0').split(';')]
    geo = next(p for p in parts if re.search(r'geok|geocod|Geokod|géocod', p, re.I))
    if re.search(r'tételbont|segmentation|Zerlegung|découpage', meth): return geo
    return parts[0] + '; ' + geo

def tel(y, L):
    row = TB[L][str(y)]; e = row[0]
    t = W['tt'][L].format(e=e)
    if y == 1945: t = {'hu': 'Telefonkönyv, 1945. október – alapkötet', 'en': 'Telephone directory, October 1945 – base volume', 'de': 'Telefonbuch, Oktober 1945 – Grundband', 'fr': 'Annuaire téléphonique, octobre 1945 – volume de base'}[L]
    p = []
    if y in TITLE: p.append(('cim', TITLE[y][0])); p.append(('eler', TITLE[y][1]))
    else: p.append(('eler', 'Hungaricana'))
    p.append(('old', row[1]))
    f, x = NF[L][NFKEY[y]]
    p.append(('tetel', fields_sentence(L) + ' ' + W['hiv'][L].format(f=f, x=x)))
    p.append(('feld', row[2] + '; ' + proc_common(L, row[2])))
    if y == 1929: p.append(('db', nfix(row[3], L)))
    else: p.append(('db', W['db'][L].format(a=n(BUD[y], L)) + (' — ' + row[0] if y in (1945, 1946) else '')))
    a, h = MAP[y]
    if y in BUD: p.append(('terk', W['terk'][L].format(a=n(a, L), r=pc(a, BUD[y], L), p=pc(h, a, L))))
    else: p.append(('terk', W['terk0'][L].format(a=n(a, L), p=pc(h, a, L))))
    if y in AGSZ: p.append(('kapcs', W['kapcs'][L].format(a=n(AGSZ[y], L), p=pc(AGSZ[y], a, L))))
    korl = dd(L, '1_2')
    if y in (1906, 1945, 1946, 1950): korl = W['noszak'][L] + '; ' + korl
    p.append(('korl', korl))
    k = 't%d' % y
    return dict(t=t, p=p, k=k if k in CROP else None, ka=kep(k, L) if k in CROP else None)

def potf(k, L):
    if k == 'p1945':
        t = {'hu': 'Telefonkönyv, 1945. október – pótfüzet', 'en': 'Telephone directory, October 1945 – supplement', 'de': 'Telefonbuch, Oktober 1945 – Nachtrag', 'fr': 'Annuaire téléphonique, octobre 1945 – supplément'}[L]
        p = [('eler', 'Hungaricana'), ('old', TB[L]['1945'][1]), ('tetel', POT[L]), ('feld', TB[L]['1945'][2]),
             ('db', {'hu': 'az alapkötettel együtt számolva (lásd: 1945. október – alapkötet)', 'en': 'counted together with the base volume (see October 1945 – base volume)', 'de': 'zusammen mit dem Grundband gezählt (siehe Oktober 1945 – Grundband)', 'fr': 'compté avec le volume de base (voir octobre 1945 – volume de base)'}[L])]
    else:
        row = TB[L]['1946']
        t = {'hu': 'Telefonkönyv, 1946. január – pótfüzet (kumulált idősík)', 'en': 'Telephone directory, January 1946 – supplement (cumulative layer)', 'de': 'Telefonbuch, Januar 1946 – Nachtrag (kumulierte Zeitschicht)', 'fr': 'Annuaire téléphonique, janvier 1946 – supplément (couche cumulée)'}[L]
        a, h = MAP[1946]
        p = [('eler', 'Hungaricana'), ('old', row[1]), ('tetel', POT[L]), ('feld', row[2] + '; ' + proc_common(L, row[2])),
             ('db', W['db'][L].format(a=n(BUD[1946], L)) + ' — ' + row[0]),
             ('terk', W['terk'][L].format(a=n(a, L), r=pc(a, BUD[1946], L), p=pc(h, a, L))),
             ('korl', W['noszak'][L] + '; ' + dd(L, '1_2'))]
    return dict(t=t, p=p, k=k, ka=kep(k, L))

# ---------- szaknévsorok (Források fül 2. szakasz + 248-as lépcsők) ----------
SZ = {1917: dict(dd='2_1', old='579–862.', sz=15525, hsz=15525, kot=13013), 1929: dict(dd='2_0', old='PDF 485–816.', sz=29087, hsz=25376, kot=24207, geo=25306),
      1936: dict(dd='2_2', old='415–620.', sz=37591, hsz=27325, kot=10884), 1947: dict(dd='2_3', old='229–382.', sz=16794, hsz=11671, kot=5864),
      1948: dict(dd='2_4', old='331–561.', sz=32415, hsz=19488, kot=5468), 1949: dict(dd='2_4', old='377–558.', sz=27320, hsz=18287, kot=5318)}
ROV = {1917: {'hu': '787 rovat', 'en': '787 headings', 'de': '787 Rubriken', 'fr': '787 rubriques'},
       1929: {'hu': '1 069 rovat', 'en': '1,069 headings', 'de': '1.069 Rubriken', 'fr': '1 069 rubriques'},
       1936: {'hu': '496 főrovat és 1 132 alrovat', 'en': '496 main headings and 1,132 subheadings', 'de': '496 Haupt- und 1.132 Unterrubriken', 'fr': '496 rubriques principales et 1 132 sous-rubriques'}}
SZT = {'hu': 'Szaknévsor, {e}', 'en': 'Classified directory, {e}', 'de': 'Branchenverzeichnis, {e}', 'fr': 'Annuaire professionnel, {e}'}
SZTET = {'hu': 'rovat (szakma) alatt: név vagy cégnév, cím, hívószám; közben keretes hirdetések és „lásd …” utalások', 'en': 'under a heading (trade): name or firm name, address, telephone number; boxed advertisements and “see …” references in between', 'de': 'unter einer Rubrik (Fach): Name oder Firmenname, Adresse, Rufnummer; dazwischen Kasteninserate und „siehe …“-Verweise', 'fr': 'sous une rubrique (métier) : nom ou raison sociale, adresse, numéro ; entre-deux, annonces encadrées et renvois « voir … »'}
def szak_method(L, y):  # a Források fül évenkénti mondatából: „…, szövegréteg:”, „…, saját OCR:” stb.
    if y == 1929: return ''
    s0 = sent(dd(L, SZ[y]['dd']), 0)
    m = re.search(r'^(.*):\s*\d', s0); pre = m.group(1) if m else ''
    return re.split(r'\d+–\d+\.?,?\s*', pre)[-1].strip(' ,')
SZKX = {1947: {'hu': 'sok hirdetéses oldal, ezért több rovatcím elveszett', 'en': 'many advertisement pages, so several headings were lost', 'de': 'viele Anzeigenseiten, daher gingen mehrere Rubrikenköpfe verloren', 'fr': 'beaucoup de pages publicitaires, d’où la perte de plusieurs rubriques'},
        1948: {'hu': 'a hirdetésekkel sűrűn tördelt oldalakon sok rovatcím elveszett; ahol a nevek betűrendje visszaugrik, a tétel rovata ismeretlennek számít', 'en': 'on pages densely broken up by advertisements many headings were lost; where the alphabetical order of names jumps back, the entry’s heading is treated as unknown', 'de': 'auf stark von Anzeigen zerstückelten Seiten gingen viele Rubrikenköpfe verloren; wo die alphabetische Namensfolge zurückspringt, gilt die Rubrik als unbekannt', 'fr': 'sur les pages très fragmentées par la publicité, de nombreuses rubriques ont été perdues ; lorsque l’ordre alphabétique recule, la rubrique est considérée comme inconnue'}}
SZKX[1949] = SZKX[1948]
SZP2 = {'hu': 'A betűrendes', 'en': 'They can', 'de': 'Über die', 'fr': 'Reliés'}
def szp1(L): x = S[L]['2_p']; return x[:x.find(SZP2[L])].strip()
def szak(y, L):
    c = SZ[y]; e = TB[L][str(y)][0]
    p = [('eler', TITLE.get(y, (None, 'Hungaricana'))[1]), ('old', c['old']), ('tetel', szp1(L) + ' ' + SZTET[L][0].upper() + SZTET[L][1:] + '.')]
    meth = szak_method(L, y)
    p.append(('feld', (meth + '; ' if meth else '') + dd(L, '2_7')))
    dbs = {'hu': f'{n(c["sz"],L)} tétel', 'en': f'{n(c["sz"],L)} entries', 'de': f'{n(c["sz"],L)} Einträge', 'fr': f'{n(c["sz"],L)} entrées'}[L]
    if y in ROV: dbs += ', ' + nfix(ROV[y][L], L)
    if c['hsz'] != c['sz']: dbs += {'hu': f'; ebből {n(c["hsz"],L)} hívószámmal', 'en': f'; {n(c["hsz"],L)} with a telephone number', 'de': f'; davon {n(c["hsz"],L)} mit Rufnummer', 'fr': f' ; dont {n(c["hsz"],L)} avec numéro'}[L]
    p.append(('db', dbs))
    if y == 1929: p.append(('terk', {'hu': f'{n(25306,L)} térképre tehető tétel ({pc(25306,29087,L)}), a kötött betűrendes tétel vagy a saját cím alapján', 'en': f'{n(25306,L)} mappable entries ({pc(25306,29087,L)}), via the linked alphabetical entry or their own address', 'de': f'{n(25306,L)} kartierbare Einträge ({pc(25306,29087,L)}), über den verknüpften alphabetischen Eintrag oder die eigene Adresse', 'fr': f'{n(25306,L)} entrées cartographiables ({pc(25306,29087,L)}), par l’entrée alphabétique reliée ou par leur propre adresse'}[L]))
    p.append(('kapcs', {'hu': f'{n(c["kot"],L)} tétel kötve a betűrendes névsorhoz ({pc(c["kot"],c["hsz"],L)} a hívószámos tételekből)', 'en': f'{n(c["kot"],L)} entries linked to the alphabetical list ({pc(c["kot"],c["hsz"],L)} of the entries with a number)', 'de': f'{n(c["kot"],L)} Einträge mit dem alphabetischen Verzeichnis verknüpft ({pc(c["kot"],c["hsz"],L)} der Einträge mit Rufnummer)', 'fr': f'{n(c["kot"],L)} entrées reliées à la liste alphabétique ({pc(c["kot"],c["hsz"],L)} des entrées avec numéro)'}[L]))
    korl = dd(L, '2_9')
    if y in SZKX: korl = SZKX[y][L] + '; ' + korl
    p.append(('korl', korl))
    k = 's%d' % y
    return dict(t=SZT[L].format(e=e), p=p, k=k, ka=kep(k, L))

# ---------- egyedi források ----------
C41DB = {'hu': '3\u00a0021 szaknévsori tétel, 423 rovat, 2\u00a0155 hívószámmal; ebből 1\u00a0533 cím szerint geokódolva. A betűrendes részből (8–30.) a szaknévsorban nem szereplő további 350 hívószámos cég, ebből 213 geokódolva',
 'en': '3,021 classified entries, 423 headings, 2,155 with a number; 1,533 of them geocoded by address. From the alphabetical part (pp. 8–30) a further 350 firms with a number not in the classified directory, 213 of them geocoded',
 'de': '3.021 Einträge des Branchenteils, 423 Rubriken, 2.155 mit Rufnummer; davon 1.533 nach Adresse geokodiert. Aus dem alphabetischen Teil (S. 8–30) weitere 350 Firmen mit Rufnummer, die nicht im Branchenverzeichnis stehen, davon 213 geokodiert',
 'fr': '3\u00a0021 entrées professionnelles, 423 rubriques, 2\u00a0155 avec numéro ; 1\u00a0533 géocodées par adresse. De la partie alphabétique (p. 8–30), 350 entreprises supplémentaires avec numéro absentes de l’annuaire professionnel, dont 213 géocodées'}
C41K = {'hu': 'válogatott, díjköteles cégjegyzék, ezért a többi évfolyamnál jóval kisebb, és a szabadfoglalkozásúak (pl. ügyvédek) alig szerepelnek benne; ágazati összetétele csak óvatosan vethető össze',
 'en': 'a selective, paid firm directory, so it is much smaller than the other volumes and professionals (e.g. lawyers) hardly appear; its sector composition can only be compared with caution',
 'de': 'ein ausgewähltes, kostenpflichtiges Firmenverzeichnis, daher viel kleiner als die übrigen Jahrgänge, Freiberufler (z. B. Rechtsanwälte) kommen kaum vor; die Branchenzusammensetzung ist nur mit Vorsicht vergleichbar',
 'fr': 'annuaire sélectif et payant, bien plus réduit que les autres, où les professions libérales (p. ex. avocats) figurent à peine ; sa composition sectorielle ne se compare qu’avec prudence'}
HAZ = {
 'i1926': dict(
  tetel={'hu': 'tulajdonos, lakcím, helyrajzi szám, emelet és az 1917-es alapbér aranykoronában', 'en': 'owner, address, lot number, storeys and the 1917 base rent in gold crowns', 'de': 'Eigentümer, Adresse, Topographische Nummer, Stockwerke und Grundmiete 1917 in Goldkronen', 'fr': 'propriétaire, adresse, numéro cadastral, étages et loyer de base de 1917 en couronnes-or'},
  db={'hu': '12\u00a0513 ingatlan, csak a belső öv; helyrajzi szám 86%-nál', 'en': '12,513 properties, inner belt only; lot number for 86%', 'de': '12.513 Liegenschaften, nur innerer Gürtel; Topographische Nummer bei 86 %', 'fr': '12\u00a0513 biens, ceinture intérieure seulement ; numéro cadastral pour 86 %'},
  terk={'hu': '10\u00a0314 ház, a saját címe szerint', 'en': '10,314 houses, by their own address', 'de': '10.314 Häuser, nach ihrer eigenen Adresse', 'fr': '10\u00a0314 maisons, d’après leur propre adresse'},
  kapcs={'hu': '6\u00a0327 biztos kapcsolat az 1933-as házakhoz: Budán helyrajzi szám, Pesten a telekátszámozás miatt cím szerint', 'en': '6,327 secure links to the 1933 houses: in Buda by lot number, in Pest by address because lots were renumbered', 'de': '6.327 sichere Verknüpfungen mit den Häusern von 1933: in Buda über die Topographische Nummer, in Pest wegen Umnummerierung über die Adresse', 'fr': '6\u00a0327 liaisons sûres avec les maisons de 1933 : à Buda par numéro cadastral, à Pest par adresse en raison de la renumérotation'}),
 'i1931': dict(
  tetel={'hu': 'utcánként és házszámonként a tulajdonos neve és a helyrajzi szám; bérjövedelem, emelet és lakcím nincs benne', 'en': 'owner’s name and lot number, by street and house number; no rental income, storeys or address', 'de': 'Name des Eigentümers und Topographische Nummer, nach Straße und Hausnummer; ohne Mieteinnahme, Stockwerke und Adresse', 'fr': 'nom du propriétaire et numéro cadastral, rue par rue et numéro par numéro ; sans revenu locatif, étages ni adresse'},
  db={'hu': '30\u00a0418 ingatlan és 8\u00a0963 sarokház-hivatkozás; helyrajzi szám 99%-nál', 'en': '30,418 properties and 8,963 corner-house references; lot number for 99%', 'de': '30.418 Liegenschaften und 8.963 Eckhausverweise; Topographische Nummer bei 99 %', 'fr': '30\u00a0418 biens et 8\u00a0963 renvois de maisons d’angle ; numéro cadastral pour 99 %'},
  terk={'hu': '24\u00a0879 ház, a saját címe szerint', 'en': '24,879 houses, by their own address', 'de': '24.879 Häuser, nach ihrer eigenen Adresse', 'fr': '24\u00a0879 maisons, d’après leur propre adresse'},
  kapcs={'hu': '22\u00a0535 kapcsolat az 1933-as házakhoz (18\u00a0849 helyrajzi szám, a többi cím szerint); ebből 17\u00a0923 biztos (egy az egyhez, egyező házszámmal)', 'en': '22,535 links to the 1933 houses (18,849 by lot number, the rest by address); 17,923 of them secure (one-to-one, matching house number)', 'de': '22.535 Verknüpfungen mit den Häusern von 1933 (18.849 über die Topographische Nummer, die übrigen über die Adresse); davon 17.923 sicher (eins zu eins, gleiche Hausnummer)', 'fr': '22\u00a0535 liaisons avec les maisons de 1933 (18\u00a0849 par numéro cadastral, les autres par adresse) ; dont 17\u00a0923 sûres (une à une, même numéro)'}),
 'i1938': dict(
  tetel={'hu': 'csak a tulajdonos neve és lakcíme; a ház címe, helyrajzi száma és bérjövedelme nincs benne', 'en': 'only the owner’s name and address; no house address, lot number or rental income', 'de': 'nur Name und Adresse des Eigentümers; ohne Hausadresse, Topographische Nummer und Mieteinnahme', 'fr': 'seulement le nom et l’adresse du propriétaire ; sans adresse de la maison, numéro cadastral ni revenu locatif'},
  db={'hu': '28\u00a0139 tulajdonostétel 12 adófelügyelőségi kerületben (I–XI. és XIV.)', 'en': '28,139 owner entries in 12 tax-inspectorate districts (I–XI and XIV)', 'de': '28.139 Eigentümereinträge in 12 Steueraufsichtsbezirken (I–XI und XIV)', 'fr': '28\u00a0139 entrées dans 12 arrondissements fiscaux (I–XI et XIV)'},
  terk={'hu': 'csak kerületi összesítés', 'en': 'district totals only', 'de': 'nur Bezirkssummen', 'fr': 'totaux par arrondissement seulement'},
  kapcs={'hu': 'házszintű kapcsolás nem lehetséges; azt dönti el, hogy az 1933 és 1942 közötti tulajdonosváltás 1937 előtt vagy után történt', 'en': 'no house-level linking possible; it decides whether a 1933–1942 change of owner happened before or after 1937', 'de': 'keine Verknüpfung auf Hausebene möglich; er entscheidet, ob ein Eigentümerwechsel 1933–1942 vor oder nach 1937 stattfand', 'fr': 'pas de liaison au niveau de la maison ; il indique si un changement de propriétaire 1933–1942 a eu lieu avant ou après 1937'}),
 'i1942': dict(
  tetel={'hu': 'az 1933-as kötet mezői, továbbá központi fűtés, lift és az adómentesség lejárata', 'en': 'the fields of the 1933 volume, plus central heating, lift and expiry of tax exemption', 'de': 'die Felder des Bandes von 1933, dazu Zentralheizung, Aufzug und Ablauf der Steuerbefreiung', 'fr': 'les champs du volume de 1933, plus chauffage central, ascenseur et fin de l’exonération fiscale'},
  db={'hu': '18\u00a0348 ingatlantétel, csak az I–X. kerület (a XI–XIV. hiányzik); helyrajzi szám 95%-nál', 'en': '18,348 property entries, districts I–X only (XI–XIV missing); lot number for 95%', 'de': '18.348 Einträge, nur Bezirke I–X (XI–XIV fehlen); Topographische Nummer bei 95 %', 'fr': '18\u00a0348 entrées, arrondissements I–X seulement (XI–XIV manquent) ; numéro cadastral pour 95 %'},
  terk={'hu': '12\u00a0515 ház, házszám pontossággal, második forrással megerősítve', 'en': '12,515 houses, to the house number, confirmed by a second source', 'de': '12.515 Häuser, hausnummerngenau, durch eine zweite Quelle bestätigt', 'fr': '12\u00a0515 maisons, au numéro, confirmées par une seconde source'},
  kapcs={'hu': '10\u00a0893 egy az egyhez kapcsolat az 1933-as házakhoz (9\u00a0567 azonos helyrajzi szám)', 'en': '10,893 one-to-one links to the 1933 houses (9,567 by identical lot number)', 'de': '10.893 Eins-zu-eins-Verknüpfungen mit den Häusern von 1933 (9.567 über gleiche Topographische Nummer)', 'fr': '10\u00a0893 liaisons une à une avec les maisons de 1933 (9\u00a0567 par numéro cadastral identique)'}),
}
I33T = {'hu': 'Minden telekhez', 'en': 'For each plot', 'de': 'Zu jedem Grundstück', 'fr': 'Pour chaque parcelle'}
NONAME = {'hu': 'a tulajdonosok neve a honlapon nem jelenik meg', 'en': 'owners’ names are not shown on the website', 'de': 'Eigentümernamen erscheinen auf der Website nicht', 'fr': 'les noms des propriétaires n’apparaissent pas sur le site'}
SZEMK = {'hu': '; a személynevek kitakarva', 'en': '; personal names masked', 'de': '; Personennamen abgedeckt', 'fr': ' ; noms de personnes masqués'}
KIVK = {'hu': '; a kivágaton kitakarva', 'en': '; masked in the excerpt', 'de': '; im Ausschnitt abgedeckt', 'fr': ' ; masqués dans l’extrait'}
RESZ = {'hu': '', 'en': '', 'de': '', 'fr': ''}  # 1938: a kivágat helye a lapon nem jelölt
REKK = {'hu': 'újrarajzolt rekordkép; a személyes adatok kitakarva', 'en': 'redrawn record view; personal data masked', 'de': 'nachgezeichnete Datensatzansicht; personenbezogene Daten abgedeckt', 'fr': 'fiche redessinée ; données personnelles masquées'}
def split_dd(s):  # „cím (…): tartalom” → (cím, tartalom)
    i = s.find(':'); return (s[:i].strip(), s[i + 1:].strip()) if i > 0 else ('', s)

def egyedi(k, L):
    if k == 'c1941':
        t = {'hu': 'Cégtelefonkönyv és szaknévsor, 1941. június', 'en': 'Business telephone and classified directory, June 1941', 'de': 'Firmentelefonbuch und Branchenverzeichnis, Juni 1941', 'fr': 'Annuaire téléphonique et professionnel des entreprises, juin 1941'}[L]
        p = [('cim', 'Budapest és környéki vállalatok, iparosok és kereskedők betűrendes telefonkönyve és telefon szaknévsora, 1941. június'), ('eler', 'Hungaricana'),
             ('old', {'hu': 'betűrendes cégjegyzék 8–30., budapesti szaknévsor 32–78.', 'en': 'alphabetical firm list pp. 8–30, Budapest classified part pp. 32–78', 'de': 'alphabetisches Firmenverzeichnis S. 8–30, Budapester Branchenteil S. 32–78', 'fr': 'liste alphabétique p. 8–30, partie professionnelle de Budapest p. 32–78'}[L]),
             ('tetel', SZTET[L][0].upper() + SZTET[L][1:] + '.'),
             ('feld', {'hu': 'saját OCR rögzített három hasábbal (a PDF szövegrétege ritkított betűs, ezért nem használható); a rovatok besorolása az 1929-es rovatnevek és kulcsszavak alapján; geokódolás az 1936–1949-es telefonkönyvi címek alapján', 'en': 'own OCR with three fixed columns (the PDF text layer is letter-spaced and unusable); headings classified via the 1929 heading names and keywords; geocoding with the 1936–1949 telephone-directory addresses', 'de': 'eigene OCR mit drei festen Spalten (die Textebene des PDF ist gesperrt gesetzt und unbrauchbar); Rubriken über die Rubrikennamen von 1929 und Stichwörter zugeordnet; Geokodierung anhand der Telefonbuchadressen 1936–1949', 'fr': 'OCR propre à trois colonnes fixes (la couche texte du PDF, en caractères espacés, est inutilisable) ; rubriques classées d’après les noms de 1929 et des mots-clés ; géocodage d’après les adresses des annuaires de 1936–1949'}[L]),
             ('db', C41DB[L]), ('korl', C41K[L])]
        return dict(t=t, p=p, k='c1941', ka=kep('c1941', L))
    if k in ('i1926', 'i1931', 'i1938', 'i1942'):
        T = {'i1926': {'hu': 'Ház- és telektulajdonosok címtára, 1926', 'en': 'Directory of house and plot owners, 1926', 'de': 'Verzeichnis der Haus- und Grundbesitzer, 1926', 'fr': 'Annuaire des propriétaires de maisons et de terrains, 1926'},
             'i1931': {'hu': 'Ház- és telekjegyzék, 1931', 'en': 'House and plot register, 1931', 'de': 'Haus- und Grundstücksverzeichnis, 1931', 'fr': 'Registre des maisons et terrains, 1931'},
             'i1938': {'hu': 'Háztulajdonosok címtára, 1938', 'en': 'Directory of house owners, 1938', 'de': 'Verzeichnis der Hausbesitzer, 1938', 'fr': 'Annuaire des propriétaires, 1938'},
             'i1942': {'hu': 'Ingatlanok címtára, 1942', 'en': 'Property directory, 1942', 'de': 'Immobilienverzeichnis, 1942', 'fr': 'Annuaire immobilier, 1942'}}[k][L]
        CIM = {'i1926': 'Budapest székesfőváros ház és telektulajdonosainak címtára, 1926 (szerk. Holub Jenő és Holub József)',
               'i1931': 'A budapesti cím- és lakásjegyzék ház- és telekjegyzéke, 1931 (Franklin-Társulat)',
               'i1938': 'Budapesti háztulajdonosok címtára, 1938 (összeáll. Szombathy Kálmán)',
               'i1942': 'Budapesti ingatlanok címtára 1942'}[k]
        UTCA = {'i1926': 66, 'i1931': 1521, 'i1942': 739}
        H = HAZ[k]; p = [('cim', CIM), ('eler', 'FSZEK BEA'), ('tetel', H['tetel'][L]), ('db', H['db'][L]), ('terk', H['terk'][L]), ('kapcs', H['kapcs'][L])]
        if k in UTCA:
            p.append(('feld', {'hu': f'geokódolás a saját nyomtatott cím szerint, az időben legközelebbi telefonkönyv alapján; a kimaradt utcafejlécek miatt hibás utcanév javítása a helyrajzi szám és a házszám alapján ({n(UTCA[k],L)} tétel)', 'en': f'geocoding by its own printed address using the nearest telephone directory in time; street names wrong because of omitted street headers corrected via lot number and house number ({n(UTCA[k],L)} entries)', 'de': f'Geokodierung nach der eigenen gedruckten Adresse anhand des zeitlich nächsten Telefonbuchs; wegen fehlender Straßenköpfe falsche Straßennamen über Topographische Nummer und Hausnummer korrigiert ({n(UTCA[k],L)} Einträge)', 'fr': f'géocodage d’après sa propre adresse imprimée avec l’annuaire le plus proche dans le temps ; noms de rue erronés (en-têtes de rue omis) corrigés par le numéro cadastral et le numéro ({n(UTCA[k],L)} entrées)'}[L]))
        p.append(('korl', NONAME[L] + KIVK[L] + ('; ' + {'hu': 'a meg nem erősíthető 2 642 tétel csak a kerületi összesítésben szerepel', 'en': 'the 2,642 entries that cannot be confirmed appear only in the district summary', 'de': 'die 2.642 nicht bestätigten Einträge erscheinen nur in der Bezirksübersicht', 'fr': 'les 2 642 entrées non confirmables ne figurent que dans la synthèse par arrondissement'}[L] if k == 'i1942' else '')))
        ka = kep(k, L)
        if k == 'i1938': ka = ka.replace(W['kep'][L].split('{m}')[1], RESZ[L])  # hely nélkül
        return dict(t=T, p=p, k=k, ka=ka + SZEMK[L])
    if k == 'i1933':
        t = {'hu': 'Budapesti ingatlanok címtára, 1933', 'en': 'Budapest property directory, 1933', 'de': 'Budapester Immobilienverzeichnis, 1933', 'fr': 'Annuaire immobilier de Budapest, 1933'}[L]
        p = [('cim', 'Budapesti ingatlanok címtára 1933 (a székesfővárosi adószámviteli hivatal adatai alapján)'), ('eler', 'FSZEK / Hungaricana (FszekCimNevTarak_18_016_01)'),
             ('tetel', (lambda x: x[x.find(I33T[L]):x.find('.', x.find(I33T[L])) + 1])(S[L]['3_p'])),
             ('feld', nfix(dd(L, '3_1'), L)), ('db', nfix(dd(L, '3_0'), L)),
             ('terk', {'hu': f'{n(26959,L)} ingatlan (94%), ebből házszámra {n(24086,L)}', 'en': f'{n(26959,L)} properties (94%), {n(24086,L)} of them to the house number', 'de': f'{n(26959,L)} Immobilien (94 %), davon {n(24086,L)} auf die Hausnummer', 'fr': f'{n(26959,L)} immeubles (94 %), dont {n(24086,L)} au numéro'}[L]),
             ('kapcs', {'hu': 'az időbeli összehasonlítás közös vonatkoztatási alapja; a kapcsolás kulcsa a helyrajzi szám', 'en': 'common reference for comparison over time; the linking key is the cadastral lot number', 'de': 'gemeinsame Bezugsbasis des Zeitvergleichs; Schlüssel der Verknüpfung ist die Topographische Nummer', 'fr': 'référence commune de la comparaison dans le temps ; la clé de liaison est le numéro cadastral'}[L]),
             ('korl', NONAME[L] + {'hu': '; a kivágaton kitakarva', 'en': '; masked in the excerpt', 'de': '; im Ausschnitt abgedeckt', 'fr': ' ; masqués dans l’extrait'}[L])]
        return dict(t=t, p=p, k='i1933', ka=kep('i1933', L).replace(W['kep'][L].split('{m}')[1], {'hu': ', bal hasáb felső része; a tulajdonosnevek kitakarva', 'en': ', upper part of the left column; owners’ names masked', 'de': ', oberer Teil der linken Spalte; Eigentümernamen abgedeckt', 'fr': ', haut de la colonne de gauche ; noms des propriétaires masqués'}[L]))
    if k == 'cm1921':
        t = {'hu': 'Cégmutató, 1921', 'en': 'Company index (Cégmutató), 1921', 'de': 'Firmenverzeichnis (Cégmutató), 1921', 'fr': 'Répertoire des entreprises (Cégmutató), 1921'}[L]
        p = [('cim', 'Cégmutató Budapest bejegyzett működő cégeiről, 1921 (Körmendy F. szerk.)'), ('eler', 'FSZEK BEA'),
             ('tetel', S[L]['4_p'].split(':', 1)[1].strip()), ('feld', nfix(dd(L, '4_1'), L)), ('db', nfix(dd(L, '4_0'), L)), ('korl', nfix(dd(L, '4_3'), L))]
        ka = kep('cm1921', L).replace(W['kep'][L].split('{m}')[1], {'hu': ', egy részvénytársaság bejegyzése', 'en': ', entry of a joint-stock company', 'de': ', Eintrag einer Aktiengesellschaft', 'fr': ', notice d’une société anonyme'}[L])
        return dict(t=t, p=p, k='cm1921', ka=ka + SZEMK[L])
    if k == 'bk':
        t = {'hu': 'BFL közjegyzői okiratok, 1920–1944', 'en': 'Notarial deeds (Budapest City Archives), 1920–1944', 'de': 'Notarielle Urkunden (Hauptstädtisches Archiv), 1920–1944', 'fr': 'Actes notariés (Archives de la Ville de Budapest), 1920–1944'}[L]
        p = [('cim', 'Közjegyzői okiratok – jegyzőkönyv aláíráshitelesítésről cégjegyzési címpéldányon'), ('eler', {'hu': 'Budapest Főváros Levéltára, Hungaricana levéltári adatbázis', 'en': 'Budapest City Archives, Hungaricana archival database', 'de': 'Hauptstädtisches Archiv Budapest, Archivdatenbank Hungaricana', 'fr': 'Archives de la Ville de Budapest, base d’archives Hungaricana'}[L]),
             ('tetel', {'hu': 'levéltári jelzet, irat, évszám; résztvevőnként név, foglalkozás vagy minőség, lakcím. ', 'en': 'archival reference, deed, year; for each participant name, occupation or capacity, address. ', 'de': 'Archivsignatur, Urkunde, Jahr; je Beteiligtem Name, Beruf oder Funktion, Adresse. ', 'fr': 'cote, acte, année ; pour chaque participant nom, profession ou qualité, adresse. '}[L] + S[L]['5_p']),
             ('feld', nfix(dd(L, '5_1'), L)), ('db', nfix(dd(L, '5_0'), L)), ('korl', nfix(dd(L, '5_3'), L))]
        return dict(t=t, p=p, k='bfl_kozjegyzoi', ka=REKK[L])
    if k == 'bb':
        t = {'hu': 'BFL büntetőügyek, 1890–1949', 'en': 'Criminal cases (Budapest City Archives), 1890–1949', 'de': 'Strafsachen (Hauptstädtisches Archiv), 1890–1949', 'fr': 'Affaires pénales (Archives de la Ville de Budapest), 1890–1949'}[L]
        db6 = re.sub(r'[;,]?[^;]*24[ ,.\u00a0]?134[^;]*$', '', dd(L, '6_0')).strip(' ;,')
        p = [('cim', 'Budapest Főváros Levéltára: Büntetőügyek adatbázis'), ('eler', {'hu': 'Hungaricana levéltári adatbázis', 'en': 'Hungaricana archival database', 'de': 'Archivdatenbank Hungaricana', 'fr': 'base d’archives Hungaricana'}[L]),
             ('tetel', {'hu': 'levéltári jelzet, irategyüttes, ügytípus, évszám, ügyszám, ügyleírás, hivatkozások; személyenként név, szerep az ügyben, születési hely, életkor, státus/foglalkozás, vallás, lakhely/telephely, jogcím', 'en': 'archival reference, fonds, case type, year, case number, description, references; for each person name, role in the case, place of birth, age, status/occupation, religion, residence/premises, charge', 'de': 'Archivsignatur, Bestand, Verfahrensart, Jahr, Aktenzahl, Beschreibung, Verweise; je Person Name, Rolle im Verfahren, Geburtsort, Alter, Stand/Beruf, Religion, Wohnort/Betriebsstätte, Anklagegrund', 'fr': 'cote, fonds, type d’affaire, année, numéro, description, renvois ; par personne nom, rôle, lieu de naissance, âge, statut/profession, religion, domicile/établissement, chef d’accusation'}[L]),
             ('feld', nfix(dd(L, '6_1'), L)), ('db', nfix(db6, L)),
             ('terk', {'hu': f'{n(24747,L)} budapesti lakcím (a vádlottak lakóhelye, nem a cselekmény helyszíne)', 'en': f'{n(24747,L)} Budapest addresses (where defendants lived, not where the offence took place)', 'de': f'{n(24747,L)} Budapester Anschriften (Wohnort der Angeklagten, nicht Tatort)', 'fr': f'{n(24747,L)} adresses budapestoises (domicile des accusés, non lieu des faits)'}[L]),
             ('korl', nfix(dd(L, '6_3'), L))]
        return dict(t=t, p=p, k='bfl_bunteto', ka=REKK[L])
    raise KeyError(k)

KULCSOK = ['t%d' % y for y in EVSZ if y != 1946] + ['p1945', 'p1946'] + ['s%d' % y for y in SZ] + ['c1941', 'i1926', 'i1931', 'i1933', 'i1938', 'i1942', 'cm1921', 'bk', 'bb']
KEPES = set(CROP) | {'bfl_kozjegyzoi', 'bfl_bunteto'}

def build(L):
    out = {}
    for k in KULCSOK:
        if k[0] == 't': d = tel(int(k[1:]), L)
        elif k[0] == 'p': d = potf(k, L)
        elif k[0] == 's': d = szak(int(k[1:]), L)
        else: d = egyedi(k, L)
        ORD = ['cim', 'eler', 'old', 'tetel', 'feld', 'db', 'terk', 'kapcs', 'korl']
        rows = sorted([(a, b) for a, b in d['p'] if b], key=lambda r: ORD.index(r[0]))
        if L == 'fr': rows = [(a, re.sub(r'(?<=[^\s\u00a0]);', '\u00a0;', b)) for a, b in rows]
        out[k] = {'t': d['t'], 'p': [[LAB[L][a], b] for a, b in rows], 'k': d['k'], 'ka': d['ka']}
    return out

if __name__ == '__main__':
    import sys
    L = sys.argv[1] if len(sys.argv) > 1 else 'hu'
    for k, v in build(L).items():
        print('■', k, '|', v['t'], '| kép:', v['k'], '|', v['ka'])
        for a, b in v['p']: print('   ', a, ':', b)
