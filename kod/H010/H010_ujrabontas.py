# H010 – összeolvadt bejegyzések újrabontása az 1948–1950-es telefonkönyv-táblákban
#
# Háttér (H009): a gyenge OCR-ű részeken a sorbontás (077_tetelbontas_ocr.py) több bejegyzést egy nyers
# sorba olvasztott; a második és további előfizetők név nélküli altételként („al”) kerültek a táblába,
# a saját szövegük a „jelleg” mezőben maradt. A 077 már keresett ilyen eseteket, de csak akkor, ha az új név
# hibátlanul nagybetűvel kezdődik, és a kezdőbetűje egyezik a sor első nevéével.
#
# Eljárás altételenként (a „jelleg” = a hívószám előtti szövegrész):
#  1. a bal margóról bevérző 1–2 betűs élőfejjelek („La”, „Lé”, „I.”) és írásjelek levágása;
#  2. elveszett vagy félreolvasott kezdőbetű pótlása az oldal uralkodó kezdőbetűjével („akatos Ferenc” → „Lakatos Ferenc”,
#     „hakatos Béla” → „Lakatos Béla”), ha az így kapott első két betű legalább háromszor előfordul az oldal főtételeinek elején;
#  3. elfogadás, ha „Vezetéknév [dr.|özv.] Utónév(né)” alakú, az utónév a kötetek gyakori utónevei között van,
#     a vezetéknév nem intézményi osztályszó, és a név betűrendben a hasábbeli előző és következő főtétel közé esik
#     (az első három betű szerint; szomszédnak csak az oldal uralkodó kezdőbetűjével induló főtétel számít);
#  4. az elfogadott altétel főtétellé válik: nev, jelleg, szulo = '', type = 'fo', H010 = 'ujrabontott'.
# Az eredeti tábla `_eredeti` néven megmarad; az id-k nem változnak.
import csv, re, sys, collections, unicodedata, json
P = sys.argv[1]; OUT = sys.argv[2]
FAJL = {1948: '04_adat_ocr/1948/077_tetelek_1948.csv', 1949: '04_adat_ocr/1949/077_tetelek_1949.csv', 1950: '04_adat_ocr/1950/077_tetelek_1950.csv'}
def fold(s):
    s = unicodedata.normalize('NFKD', (s or '').lower())
    return ''.join(c for c in s if not unicodedata.combining(c))
NOTN = set(map(fold, '''Lakása Lakás Iroda Irodája Üzlete Gyára Raktára Telepe Fióküzlete Igazgatója Igazgatóság Pénztár Könyvelés
Titkárság Osztály Elnök Elnöke Szerkesztőség Kiadóhivatal Nyomda Műhely Műhelye Üzem Üzeme Központ Rendelő Rendelője Villa Nyári
Igazgató Titkár Főnök Főnöke Vezérigazgató Ugyanott Személyzeti Pénzügyi Gazdasági Műszaki Beszerzési Értékesítési Ügyviteli
Számviteli Tervosztály Gondnokság Anyagos Anyagosztály Főkönyvelő Ellenőrzés Portás Porta Raktár Telep Gyár Fiók Fiókja Üzletvezető
Ügyvezető Főosztály Csoport Labor Laboratórium Kórház Iskola Hivatal Budapest Budapesti Magyar Állami Nemzeti Szövetkezet'''.split()))
CAP = 'A-ZÁÉÍÓÖŐÚÜŰ'; LOW = 'a-záéíóöőúüű'
NAME = re.compile(rf'^([{CAP}][{LOW}]{{2,}}(?:-[{CAP}][{LOW}]{{2,}})?)\s*,?\s+(?:(dr\.|özv\.|ifj\.|id\.)\s+)?([{CAP}{LOW}][{LOW}]{{2,}}(?:né)?)(?=[\s,.;/]|$)')
def rows(ev):
    with open(P + FAJL[ev], encoding='utf-8-sig') as f:
        r = csv.DictReader(f, delimiter=';'); return r.fieldnames, list(r)
# gyakori utónevek a három kötet főtételeinek második szavából (≥ 40 előfordulás), „-né” végződés nélkül
uto = collections.Counter(); TAB = {}
for ev in FAJL:
    cols, R = rows(ev); TAB[ev] = (cols, R)
    for x in R:
        if x['type'] != 'fo': continue
        m = NAME.match(x['nev'] or '')
        if m: uto[re.sub('ne$', '', fold(m.group(3)))] += 1
UTO = {w for w, n in uto.items() if n >= 40 and len(w) >= 3} - NOTN - {'intezet', 'ipari', 'kisipari', 'orszagos', 'kozponti', 'fovarosi', 'altalanos', 'kereskedelmi', 'vallalat', 'szovetkezet'}   # intézménynévből bekerült „utónevek”
stat = {}
for ev, (cols, R) in TAB.items():
    # hasáb-sorrend: (oldal, hasáb, y); a főtételek neve és kezdőbetű-blokkja
    idx = sorted(range(len(R)), key=lambda i: (int(R[i]['page']), int(R[i]['col']), int(R[i]['y']), R[i]['id']))
    fo_all = [i for i in idx if R[i]['type'] == 'fo' and NAME.match(R[i]['nev'] or '')]
    pre2 = collections.defaultdict(collections.Counter); ini = collections.defaultdict(collections.Counter)
    for i in fo_all: pre2[R[i]['page']][fold(R[i]['nev'])[:2]] += 1; ini[R[i]['page']][fold(R[i]['nev'])[:1]] += 1
    # a betűrendi szomszédoknál csak az oldal uralkodó kezdőbetűjével induló (tehát nem félreolvasott) főtételek számítanak
    PINI = {p: c.most_common(1)[0][0] for p, c in ini.items()}
    fo_pos = [i for i in fo_all if fold(R[i]['nev'])[:1] == PINI[R[i]['page']]]
    rank = {i: k for k, i in enumerate(idx)}; fo_rank = [rank[i] for i in fo_pos]
    import bisect
    c = collections.Counter(); minta = []
    for i in idx:
        x = R[i]
        if x['type'] != 'al': continue
        c['al'] += 1
        h = re.sub(rf'^[^{CAP}{LOW}]+', '', x['jelleg'] or '')
        h = re.sub(rf'^(?:[{CAP}][{LOW}]?\.?\s+)+(?=[{CAP}{LOW}][{LOW}]{{2,}}\s)', '', h)   # margójelek
        blokk = pre2[x['page']]
        if not blokk: continue
        B = PINI[x['page']]
        jel = [h]
        if h[:1].islower():                                         # kezdőbetű-pótlás
            jel = [B[0].upper() + h, B[0].upper() + h[1:]]
        hit = None
        for cand in jel:
            m = NAME.match(cand)
            if not m: continue
            vez, rang, ut = m.groups()
            if fold(vez) in NOTN or re.sub('ne$', '', fold(ut)) not in UTO: continue
            if cand is not h and blokk[fold(vez)[:2]] < 3: continue
            # betűrend: előző és következő névvel ellátott főtétel a hasábsorrendben
            k = bisect.bisect_left(fo_rank, rank[i])
            prev = fold(R[fo_pos[k - 1]]['nev'])[:3] if k > 0 else ''
            nxt = fold(R[fo_pos[k]]['nev'])[:3] if k < len(fo_pos) else '~'
            if not (prev <= fold(vez)[:3] <= nxt): c['betusorrend_elutasitva'] += 1; continue
            hit = (cand, m); break
        if not hit: continue
        cand, m = hit
        nev = ' '.join(g for g in (m.group(1), m.group(3)[0].upper() + m.group(3)[1:], m.group(2)) if g)
        x.update(type='fo', nev=nev, jelleg=cand[m.end():].strip(' ,;/'), szulo='', H010='ujrabontott' + ('_kezdobetu' if cand is not h else ''))
        c['ujrabontott'] += 1; c['ebbol_kezdobetu'] += cand is not h
        if len(minta) < 25: minta.append((x['id'], (x['raw'] or '')[:70], nev))
    for x in R: x.setdefault('H010', '')
    with open(OUT + f'077_tetelek_{ev}.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, cols + ['H010'], delimiter=';'); w.writeheader(); w.writerows(R)
    stat[ev] = dict(c, fo_elotte=sum(1 for x in R if x['type'] == 'fo') - c['ujrabontott'], fo_utana=sum(1 for x in R if x['type'] == 'fo'))
    print(ev, stat[ev]); [print('   ', s) for s in minta[:12]]
stat['utonevek'] = len(UTO)
json.dump(stat, open(OUT + 'H010_stat.json', 'w'), ensure_ascii=False, indent=1)
