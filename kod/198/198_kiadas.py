# 198 – nyilvános kiadás: a belső munkaszámok (pl. „(196)”, „(006, 196)”, „V001–V006”) eltávolítása
# a honlap szövegéből. A belső változat (site/) változatlan marad; a nyilvános fájlok a kiadas/pub mappába kerülnek.
import re, sys, os, json, shutil
SITE = '/home/claude/work/site/'; PUB = '/home/claude/work/kiadas/pub/'
SZ = r'V?[0-2]\d\d(?:[–-]V?[0-2]\d\d)?'
BETU = 'A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüűàâçéèêëîïôûùüÿœæÄÖÜäöüß'
R_PAREN = re.compile(r'(?<=[' + BETU + r'0-9%.:;”“"»)\]]) \((?:' + SZ + r')(?:, ?' + SZ + r')*\)')
FIX = [  # szövegszerű hivatkozások (hu/en/fr/de)
    (r' ?\(a 164-es kulcs és a 165-ös egységesítés továbbfejlesztésével\)', ''),
    (r' ?\(a 164-es fájlok\)', ''),
    (r' ?Részletek: 051–054\.', ''),
    (r' ?\(V001–V006\)', ''),
    (r' \((?:fichiers|Dateien) 164\)', ''),
    (r' ?\([^()<>]*\b164\b[^()<>]*\b165\b[^()<>]*\)', ''),
    (r'Részletek: 037 és 038 jelentés, valamint a ', 'Részletek: a '), (r'Details: reports 037 and 038, and the ', 'Details: the '),
    (r'Détails : rapports 037 et 038, ainsi que la ', 'Détails : la '), (r'Einzelheiten: Berichte 037 und 038 sowie die ', 'Einzelheiten: die '),
    (r' ?\(the 164 key[^)]*\)', ''), (r' ?\(the 164 files\)', ''), (r' ?Details: 051–054\.', ''),
    (r' ?\(la clé 164[^)]*\)', ''), (r' ?\(les fichiers 164\)', ''), (r' ?Détails : 051–054\.', ''),
    (r' ?\(des Schlüssels 164[^)]*\)', ''), (r' ?\(die 164er-Dateien\)', ''), (r' ?Details: 051–054\.', ''),
]
DOCFIX = [
    (r' a projekt munkamappájában\s+számozott formában megvannak \(002–072\)\.', ' a projekt munkamappájában megvannak.'),
    (r'A 031-es lépés nem töröl sort\.', 'Az összevonás nem töröl sort.'),
    (r'A 037-es jelentés 8 rovatot', 'Az első, belső ellenőrzés 8 rovatot'),
    (r'<li><a href="#hivatkozott-munkafájlok"\s+id="toc-hivatkozott-munkafájlok">Hivatkozott munkafájlok</a></li>\s*', ''),
    (r'<h2 id="hivatkozott-munkafájlok">Hivatkozott munkafájlok</h2>\s*<ul>.*?</ul>\s*', ''),
]
naplo = []
def tisztit(s, fajl, extra=()):
    for a, b in list(FIX) + list(extra):
        for m in re.finditer(a, s, re.S): naplo.append((fajl, m.group(0)[:90]))
        s = re.sub(a, b, s, flags=re.S)
    for m in R_PAREN.finditer(s): naplo.append((fajl, s[max(0, m.start() - 40):m.end()].replace('\n', ' ')))
    return R_PAREN.sub('', s)
FAJLOK = ['index.html', 'en/index.html', 'fr/index.html', 'de/index.html', 'data/idoretegek.json', 'data/racs/idoretegek_50.json',
          'data/racs/idoretegek_100.json', 'data/racs/idoretegek_200.json', 'data/racs/idoretegek_500.json', 'data/cegek_attekintes.json', 'data/cegek_1921.json']
DOCS = ['docs/tanulmany1_feldolgozas.html', 'docs/tanulmany2_besorolas.html']
if os.path.exists(PUB): shutil.rmtree(PUB)
for f in FAJLOK + DOCS:
    s = open(SITE + f, encoding='utf-8').read()
    t = tisztit(s, f, DOCFIX if f in DOCS else ())
    os.makedirs(os.path.dirname(PUB + f) or PUB, exist_ok=True)
    if f.endswith('.json'): json.loads(t)
    open(PUB + f, 'w', encoding='utf-8').write(t)
with open('/home/claude/work/kiadas/198_naplo.tsv', 'w') as g:
    for f, m in naplo: g.write(f'{f}\t{m}\n')
print(len(naplo), 'törlés')
