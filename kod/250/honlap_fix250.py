# 250 – a honlap szövegeinek és beágyazott adatainak frissítése a szaknévsor–betűrendes kapcsolás
# újrafuttatása után (17. tétel), valamint a 19–23. tétel; négy nyelv.
# Használat: python3 honlap_fix250.py <régi oldalak könyvtára> <új oldalak könyvtára> <lapkivágatok könyvtára>
import json, os, re, shutil, sys, base64
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from forrasleiras_adatok250 import build

SRC, DST, KIV = sys.argv[1], sys.argv[2], sys.argv[3]
if os.path.exists(DST): shutil.rmtree(DST)
shutil.copytree(SRC, DST)
PAGES = [('index.html', 'hu'), ('en/index.html', 'en'), ('de/index.html', 'de'), ('fr/index.html', 'fr')]
LOG = []

def rep(s, a, b, L, tag, n=None):
    c = s.count(a)
    assert c >= 1, f'{L} {tag}: nincs meg: {a[:90]}'
    if n is not None: assert c == n, f'{L} {tag}: {c} előfordulás, várt {n}'
    LOG.append((L, tag, c)); return s.replace(a, b)

# ---------- beágyazott adatok ----------
IVBONT_RE = r'const IVBONT=\{[^;]*\};'
IVBONT = 'const IVBONT={1917:[10812,5261,889],1929:[20336,0,0],1936:[9496,10570,1828],1947:[3852,7996,539],1948:[3033,11122,782],1949:[2639,11275,987]};'
IPAR = json.load(open(os.path.join(HERE, '250_ipar_adatlepcsok.json')))
IPAR_T = 'IPAR_T=' + json.dumps(IPAR, separators=(',', ':')) + ';'

def fkot(s, L):
    key = 'const FKOT='; i = s.find(key) + len(key); assert s.count(key) == 1
    j = json.JSONDecoder().raw_decode(s[i:])[1]
    return s[:i] + json.dumps(build(L), ensure_ascii=False, separators=(',', ':')) + s[i + j:]

# ---------- szövegcserék (régi, új, várt darabszám vagy None) ----------
NP = '\u00a0'
T = {
 'hu': [
  # 17. tétel: Források, szaknévsorok
  ('15 525 tétel, 787 rovat; 83%-uk hívószám alapján kötve', '15 525 tétel, 787 rovat; 84%-uk hívószám alapján kötve', 1),
  ('17,1%-ról 11,2%-ra', '17,1%-ról 11,1%-ra', 1),
  ('a szaknévsori hívószámok 88%-a megtalálható a betűrendes OCR-ben', 'a 27 325 hívószámos tétel 57%-ának száma szerepel a térképi előfizetők között, 40%-uk hívószám és név alapján kötve a betűrendes névsorhoz', 1),
  ('40,8%-ról 34,3%-ra', '40,8%-ról 34,2%-ra', 1),
  ('45,6%-ról 43,1%-ra', '45,6%-ról 43,0%-ra', 1),
  # 22. tétel: a 20 kategória tartalma
  ('a rovatok 20 ágazatba sorolása', 'a rovatok besorolása 19 szakmai ágazatba és a „Magánszemélyek és egyéb” csoportba', None),
  ('1 069 rovatban és 20 ágazatban', '1 069 rovatban, 19 szakmai ágazatban és a „Magánszemélyek és egyéb” csoportban', 1),
  ('a szaknévsor rovatai és 20 ágazata', 'a szaknévsor rovatai és ágazatai (19 szakmai ágazat és a „Magánszemélyek és egyéb” csoport)', 1),
  # 19. tétel
  ('1906-ban a PDF-be ágyazott szövegréteg', '1906-ban és 1917-ben a PDF-be ágyazott szövegréteg', None),
  # 21. tétel
  ('Az 1906-os címek 92%-a került térképre (82% házszámra)', 'Az 1906-os címek 93%-a került térképre (74% házszámra)', 1),
  # 23. tétel: az asszisztens háttérszövege
  ('(36 991 tétel; betűrendes rész + szaknévsor)', '(37 484 térképre tett előfizető; betűrendes rész + szaknévsor)', 1),
  # DBSCAN (1929)
  ('14–38 kis darabra esik szét, és a tételek 21–49%-a', '14–36 kis darabra esik szét, és a tételek 20–48%-a', 1),
  ('élelmiszer-csoportot 32–68 apró darabra', 'élelmiszer-csoportot 27–78 apró darabra', 1),
  ('gép–jármű sűrűsödések tételeinek 42%-a', 'gép–jármű sűrűsödések tételeinek 43%-a', 1),
  # közös tengelyek
  ('(1917–1949) 523 cellájából', '(1917–1949) 537 cellájából', 1),
  # forró pontok
  ('összesen 30–55 cella állja ki a próbát', 'összesen 29–54 cella állja ki a próbát', 1),
  ('minden évben 4–14 forró cella, szinte kizárólag a Lipótvárosban', 'minden évben 3–15 forró cella, szinte kizárólag a Lipótvárosban', 1),
  ('1929-ben 12, 1947-ben 8, 1948-ban 2 forró cella', '1929-ben 12, 1947-ben 6, 1948-ban 2 forró cella', 1),
  ('egészségügy 1947–1948-ban a VIII. kerületben (2–3)', 'egészségügy 1936-ban és 1947–1948-ban a VIII. kerületben (1–3; 1947-ben egy cella a IX. kerületben is)', 1),
  ('élelmiszer 1949-ben a IX. kerületben (3)', 'élelmiszer 1949-ben a IX. kerületben (2)', 1),
  ('127–194 forró cellát jelölne, három-ötször annyit, mint a permutációs próba', '126–194 forró cellát jelölne, 3,2–5,5-szer annyit, mint a permutációs próba', 1),
  # cégállomány
  ('1906-ban 20%, 1929-ben 7%, 1950-ben 3%', '1906-ban 20%, 1929-ben 8%, 1950-ben 6%', 1),
  ('ezért a városi cégarány magas (15%)', 'ezért a városi cégarány magas (18%)', 1),
 ],
 'en': [
  ('15,525 entries, 787 headings; 83% linked to the alphabetical list by telephone number', '15,525 entries, 787 headings; 84% linked to the alphabetical list by telephone number', 1),
  ('from 17.1% to 11.2%', 'from 17.1% to 11.1%', 1),
  ('88% of classified-directory numbers are found in the alphabetical OCR', '57% of the 27,325 entries with a number have their number among the mapped subscribers; 40% are linked to the alphabetical list by number and name', 1),
  ('from 40.8% to 34.3%', 'from 40.8% to 34.2%', 1),
  ('from 45.6% to 43.1%', 'from 45.6% to 43.0%', 1),
  ('headings grouped into 20 sectors', 'headings grouped into 19 professional sectors and the “Private persons and other” group', None),
  ('1,069 headings and 20 sectors', '1,069 headings, 19 professional sectors and the “Private persons and other” group', 1),
  ('the headings and 20 sectors of the classified directory', 'the headings and sectors of the classified directory (19 professional sectors and the “Private persons and other” group)', 1),
  ('for 1906 the text layer embedded in the PDF', 'for 1906 and 1917 the text layer embedded in the PDF', None),
  ('<b>Helyek.</b> 92% of the 1906 addresses were mapped (82% to the house number)', '<b>Places.</b> 93% of the 1906 addresses were mapped (74% to the house number)', 1),
  ('(36,991 entries; alphabetical part + classified directory)', '(37,484 mapped subscribers; alphabetical part + classified directory)', 1),
  ('14–38 small pieces and 21–49% of entries', '14–36 small pieces and 20–48% of entries', 1),
  ('food groups into 32–68 small pieces', 'food groups into 27–78 small pieces', 1),
  ('42% of the entries of the engineering and vehicle concentrations', '43% of the entries of the engineering and vehicle concentrations', 1),
  ('from the 523 cells of all six years', 'from the 537 cells of all six years', 1),
  ('30–55 cells in all pass the test', '29–54 cells in all pass the test', 1),
  ('4–14 hot cells every year, almost exclusively in Lipótváros', '3–15 hot cells every year, almost exclusively in Lipótváros', 1),
  ('12 hot cells in 1929, 8 in 1947 and 2 in 1948', '12 hot cells in 1929, 6 in 1947 and 2 in 1948', 1),
  ('health care in district VIII in 1947–1948 (2–3)', 'health care in district VIII in 1936 and 1947–1948 (1–3; in 1947 also one cell in district IX)', 1),
  ('food in district IX in 1949 (3)', 'food in district IX in 1949 (2)', 1),
  ('127–194 hot cells per year on the same data, three to five times as many as the permutation test', '126–194 hot cells per year on the same data, 3.2 to 5.5 times as many as the permutation test', 1),
  ('20% in 1906, 7% in 1929, 3% in 1950', '20% in 1906, 8% in 1929, 6% in 1950', 1),
  ('firm share (15%)', 'firm share (18%)', 1),
 ],
 'de': [
  ('15.525 Einträge, 787 Rubriken; 83 % über die Rufnummer', '15.525 Einträge, 787 Rubriken; 84 % über die Rufnummer', 1),
  ('von 17,1 % auf 11,2 %', 'von 17,1 % auf 11,1 %', 1),
  ('88 % der Nummern finden sich im alphabetischen OCR', 'bei 57 % der 27.325 Einträge mit Rufnummer kommt die Nummer unter den kartierten Teilnehmern vor; 40 % sind über Rufnummer und Name mit dem alphabetischen Verzeichnis verknüpft', 1),
  ('von 40,8 % auf 34,3 %', 'von 40,8 % auf 34,2 %', 1),
  ('von 45,6 % auf 43,1 %', 'von 45,6 % auf 43,0 %', 1),
  ('Zuordnung der Rubriken zu 20 Branchen', 'Zuordnung der Rubriken zu 19 Berufsbranchen und der Gruppe „Privatpersonen und Sonstige“', None),
  ('1.069 Rubriken und 20 Branchen', '1.069 Rubriken, 19 Berufsbranchen und die Gruppe „Privatpersonen und Sonstige“', 1),
  ('die Rubriken und 20 Branchen des Branchenverzeichnisses', 'die Rubriken und Branchen des Branchenverzeichnisses (19 Berufsbranchen und die Gruppe „Privatpersonen und Sonstige“)', 1),
  ('1906 die im PDF eingebettete Textebene', '1906 und 1917 die im PDF eingebettete Textebene', None),
  ('<b>Helyek.</b> 92 % der Adressen von 1906 wurden kartiert (82 % hausnummerngenau)', '<b>Orte.</b> 93 % der Adressen von 1906 wurden kartiert (74 % hausnummerngenau)', 1),
  ('(36.991 Einträge; alphabetischer Teil + Branchenverzeichnis)', '(37.484 kartierte Teilnehmer; alphabetischer Teil + Branchenverzeichnis)', 1),
  ('14–38 kleine Teile, und 21–49 % der Einträge', '14–36 kleine Teile, und 20–48 % der Einträge', 1),
  ('Lebensmittelgruppen in 32–68 kleine Teile', 'Lebensmittelgruppen in 27–78 kleine Teile', 1),
  ('42 % der Einträge der Maschinen- und Fahrzeugverdichtungen', '43 % der Einträge der Maschinen- und Fahrzeugverdichtungen', 1),
  ('aus den 523 Zellen aller sechs Jahre', 'aus den 537 Zellen aller sechs Jahre', 1),
  ('insgesamt 30–55 Zellen den Test', 'insgesamt 29–54 Zellen den Test', 1),
  ('jedes Jahr 4–14 heiße Zellen', 'jedes Jahr 3–15 heiße Zellen', 1),
  ('1947 acht und 1948 zwei heiße Zellen', '1947 sechs und 1948 zwei heiße Zellen', 1),
  ('Gesundheitswesen 1947–1948 im VIII. Bezirk (2–3)', 'Gesundheitswesen 1936 und 1947–1948 im VIII. Bezirk (1–3; 1947 auch eine Zelle im IX. Bezirk)', 1),
  ('Lebensmittel 1949 im IX. Bezirk (3)', 'Lebensmittel 1949 im IX. Bezirk (2)', 1),
  ('jährlich 127–194 heiße Zellen ausweisen, drei- bis fünfmal so viele wie der Permutationstest', 'jährlich 126–194 heiße Zellen ausweisen, 3,2- bis 5,5-mal so viele wie der Permutationstest', 1),
  ('1906 20 %, 1929 7 %, 1950 3 %', '1906 20 %, 1929 8 %, 1950 6 %', 1),
  ('Firmenanteil (15 %)', 'Firmenanteil (18 %)', 1),
 ],
 'fr': [
  ('15 525 entrées, 787 rubriques ; 83 % reliées à la liste alphabétique par le numéro', '15 525 entrées, 787 rubriques ; 84 % reliées à la liste alphabétique par le numéro', 1),
  ('de 17,1 % à 11,2 %', 'de 17,1 % à 11,1 %', 1),
  ('88 % des numéros se retrouvent dans l’OCR alphabétique', '57 % des 27 325 entrées avec numéro ont leur numéro parmi les abonnés cartographiés ; 40 % sont reliées à la liste alphabétique par le numéro et le nom', 1),
  ('de 40,8 % à 34,3 %', 'de 40,8 % à 34,2 %', 1),
  ('de 45,6 % à 43,1 %', 'de 45,6 % à 43,0 %', 1),
  ('classement des rubriques en 20 secteurs', 'classement des rubriques en 19 secteurs professionnels et le groupe « Particuliers et autres »', None),
  ('1 069 rubriques et 20 secteurs', '1 069 rubriques, 19 secteurs professionnels et le groupe « Particuliers et autres »', 1),
  ('les rubriques et les 20 secteurs de l’annuaire professionnel', 'les rubriques et les secteurs de l’annuaire professionnel (19 secteurs professionnels et le groupe « Particuliers et autres »)', 1),
  ('pour 1906, la couche texte intégrée au PDF', 'pour 1906 et 1917, la couche texte intégrée au PDF', None),
  ('<b>Helyek.</b> 92 % des adresses de 1906 ont été placées sur la carte (82 % au numéro)', '<b>Lieux.</b> 93 % des adresses de 1906 ont été placées sur la carte (74 % au numéro)', 1),
  ('(36 991 entrées ; partie alphabétique + annuaire professionnel)', '(37 484 abonnés cartographiés ; partie alphabétique + annuaire professionnel)', 1),
  ('14–38 petits morceaux et 21–49 % des entrées', '14–36 petits morceaux et 20–48 % des entrées', 1),
  ('alimentation en 32–68 petits morceaux', 'alimentation en 27–78 petits morceaux', 1),
  ('42 % des entrées des concentrations mécanique–véhicules', '43 % des entrées des concentrations mécanique–véhicules', 1),
  ('à partir des 523 cellules des six années', 'à partir des 537 cellules des six années', 1),
  ('30 à 55 cellules au total passent le test', '29 à 54 cellules au total passent le test', 1),
  ('4 à 14 cellules chaudes chaque année', '3 à 15 cellules chaudes chaque année', 1),
  ('12 cellules chaudes en 1929, 8 en 1947 et 2 en 1948', '12 cellules chaudes en 1929, 6 en 1947 et 2 en 1948', 1),
  ('santé dans le VIIIe en 1947–1948 (2–3)', 'santé dans le VIIIe en 1936 et en 1947–1948 (1–3 ; en 1947, aussi une cellule dans le IXe)', 1),
  ('alimentation dans le IXe en 1949 (3)', 'alimentation dans le IXe en 1949 (2)', 1),
  ('127 à 194 cellules chaudes par an, trois à cinq fois plus que le test par permutation', '126 à 194 cellules chaudes par an, 3,2 à 5,5 fois plus que le test par permutation', 1),
  ('20 % en 1906, 7 % en 1929, 3 % en 1950', '20 % en 1906, 8 % en 1929, 6 % en 1950', 1),
  ('part élevée des entreprises (15 %)', 'part élevée des entreprises (18 %)', 1),
 ],
}

# ---------- 20. tétel: a gyűjtőcsoportok táblázata (250h, az új adatból) ----------
GY = [  # év, N, Magán, ebből fogl., Besorolatlan, −1, ebből fogl.
 (1906, 9132, 202, 78, None, 1504, 58), (1917, 19087, 893, 462, None, 2125, 59), (1929, 37484, 544, 34, 53, 17095, 7870),
 (1936, 33297, 1834, 536, None, 11403, 768), (1948, 22768, 782, 226, None, 7831, 723), (1949, 26163, 987, 294, None, 11262, 876),
 (1950, 38351, 1401, 409, None, 20307, 787)]
SEP = {'hu': ' ', 'en': ',', 'de': '.', 'fr': ' '}
PSP = {'hu': '', 'en': '', 'de': ' ', 'fr': ' '}
DEC = {'hu': ',', 'en': '.', 'de': ',', 'fr': ','}
HDR = {'hu': '<tr><th>Év</th><th>Tétel</th><th>Magánszemélyek és egyéb</th><th>ebből foglalkozás-jelzéssel</th><th>Besorolatlan</th><th>Szaknévsoron kívüli</th><th>ebből foglalkozás-jelzéssel</th></tr>',
       'en': '<tr><th>Year</th><th>Entries</th><th>Private persons and other</th><th>of which with an occupation</th><th>Unclassified</th><th>Outside the classified directory</th><th>of which with an occupation</th></tr>',
       'de': '<tr><th>Jahr</th><th>Einträge</th><th>Privatpersonen und Sonstige</th><th>davon mit Berufsangabe</th><th>Nicht zugeordnet</th><th>Außerhalb des Branchenverzeichnisses</th><th>davon mit Berufsangabe</th></tr>',
       'fr': '<tr><th>Année</th><th>Entrées</th><th>Particuliers et autres</th><th>dont avec profession</th><th>Non classé</th><th>Hors annuaire professionnel</th><th>dont avec profession</th></tr>'}
def nf(x, L): return f'{x:,}'.replace(',', SEP[L])
def pf(a, b, L, d=0):
    v = 100 * a / b; t = f'{v:.{d}f}'.replace('.', DEC[L]); return f'{t}{PSP[L]}%'
def gy_table(L):
    rows = [HDR[L]]
    for ev, n, m, mf, b, x, xf in GY:
        rows.append(f'<tr><td>{ev}</td><td>{nf(n, L)}</td><td>{nf(m, L)} ({pf(m, n, L, 1)})</td><td>{nf(mf, L)} ({pf(mf, m, L)})</td>'
                    f'<td>{nf(b, L) if b else "–"}</td><td>{nf(x, L)} ({pf(x, n, L)})</td><td>{nf(xf, L)} ({pf(xf, x, L)})</td></tr>')
    return '<table class="ev">' + '\n  '.join(rows) + '</table>'
GYKEY = {'hu': 'A gyűjtőcsoportok mérete.', 'en': 'residual groups.', 'de': 'Größe der Restgruppen.', 'fr': 'groupes résiduels.'}

for path, L in PAGES:
    p = os.path.join(DST, path); s = open(p, encoding='utf-8').read(); n0 = len(s)
    assert len(re.findall(IVBONT_RE, s)) == 1; s = re.sub(IVBONT_RE, IVBONT, s); LOG.append((L, 'IVBONT', 1))
    assert len(re.findall(r'IPAR_T=\{.*?\}\};', s)) == 1; s = re.sub(r'IPAR_T=\{.*?\}\};', lambda m: IPAR_T, s); LOG.append((L, 'IPAR_T', 1))
    s = fkot(s, L); LOG.append((L, 'FKOT', 1))
    for a, b, n in T[L]: s = rep(s, a, b, L, a[:40], n)
    i = s.find(GYKEY[L]); assert i > 0 and s.count(GYKEY[L]) == 1
    j = s.find('<table class="ev">', i); k = s.find('</table>', j) + len('</table>'); assert 0 < j - i < 600
    s = s[:j] + gy_table(L) + s[k:]; LOG.append((L, 'gyűjtőcsoport-táblázat', 1))
    open(p, 'w', encoding='utf-8').write(s); print(path, n0, '->', len(s))

# ---------- lapkivágatok ----------
fk = os.path.join(DST, 'data', 'forras_kivagatok.json'); D = json.load(open(fk))
for k in ('i1926', 'i1931', 'i1938', 'i1942', 'cm1921'):
    D[k] = base64.b64encode(open(os.path.join(KIV, k + '.jpg'), 'rb').read()).decode()
json.dump(D, open(fk, 'w'), separators=(',', ':')); print('forras_kivagatok.json', len(D), 'kulcs', os.path.getsize(fk))
for r in LOG: pass
print(len(LOG), 'csere rendben')
