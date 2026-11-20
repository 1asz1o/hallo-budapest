# szövegszakaszok kinyerése az index.html-ből fordításhoz (i18n)
import re, json, sys
SRC = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/site/index.html'
s = open(SRC, encoding='utf-8').read()
HU = re.compile(r'[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]|\b(és|az|egy|nem|van|nincs|vagy|ahol|minden|szerint|alatt|után|előtt|térkép|cella|utca|kötet|tétel|év|fül|oldal|adat|forrás|kattints|mutató|rács|bezár|keresés|ágazat|előfizető|kerület|ma|csak|meg|ki|be|fel|le)\b', re.I)
CODE = re.compile(r'(=>|==|&&|\|\||;|=\s*[\w\[{(]|\bconst\b|\blet\b|\bfunction\b|\breturn\b|\.forEach|\.map\(|\.join\(|document\.|getElementById|\bvar\(|px;|rgba?\()')
RUN = re.compile(r"[^<>`${}'\"\n\\]+")
def jelolt(t):
    t2 = t.strip()
    if len(t2) < 2 or not re.search(r'[A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű]{2,}', t2): return False
    if CODE.search(t2): return False
    if re.fullmatch(r'[\w.#:%/-]+', t2) and not re.search(r'[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]', t2): return False   # azonosító, CSS-osztály, útvonal
    if re.match(r'^(https?:|data/|img/|docs/|#[0-9a-f]{3,6}$)', t2): return False
    if t2.startswith(('//', '/*', '*', '#')) or t2.endswith('*/'): return False          # kódmegjegyzés
    if re.search(r'\w:\w+\.\w|\w\.properties|\bp\.\w|\bt\[\d', t2): return False      # objektum-literál, kódkifejezés
    return bool(HU.search(t2))
# a <style> blokkokat kihagyjuk
skip = [(m.start(), m.end()) for m in re.finditer(r'<style[\s\S]*?</style>', s)]
out = {}
cm = [(m.start(), m.end()) for m in re.finditer(r'/\*[\s\S]*?\*/|(?<![:\w])//[^\n]*', s)]
for m in RUN.finditer(s):
    if any(a <= m.start() < b for a, b in skip + cm): continue
    bal = s[max(0, m.start() - 4):m.start()]; jobb = s[m.end():m.end() + 4]
    if re.search(r'[=!]==?\s*.$', bal) or re.match(r'.\s*[=!]==?', jobb): continue          # összehasonlításban szereplő érték: nem fordítjuk
    t = m.group(0).strip()
    if jelolt(t): out.setdefault(t, 0); out[t] += 1
json.dump(sorted(out), open('/home/claude/work/i18n/hu_szakaszok.json', 'w'), ensure_ascii=False, indent=0)
print(len(out), sum(len(k) for k in out))
