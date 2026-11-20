# második kör: az első szűrőn (kódgyanú: ; = stb.) fennakadt, de prózai magyar szakaszok
import re, json
s = open('/home/claude/work/site/index.html', encoding='utf-8').read()
L1 = set(json.load(open('hu_szakaszok.json')))
RUN = re.compile(r"[^<>`${}'\"\n\\]+")
skip = [(m.start(), m.end()) for m in re.finditer(r'<style[\s\S]*?</style>', s)] + [(m.start(), m.end()) for m in re.finditer(r'/\*[\s\S]*?\*/|(?<![:\w])//[^\n]*', s)]
KOD = re.compile(r'(=>|&&|\|\||\bconst\b|\blet\b|\bfunction\b|\breturn\b|\.forEach|\.map\(|\.join\(|document\.|getElementById|\w\.\w+\(|\w\[\d|^[,.;:)\]]*\w+:)')
out = []
for m in RUN.finditer(s):
    if any(a <= m.start() < b for a, b in skip): continue
    bal = s[max(0, m.start() - 4):m.start()]; jobb = s[m.end():m.end() + 4]
    if re.search(r'[=!]==?\s*.$', bal) or re.match(r'.\s*[=!]==?', jobb): continue
    t = m.group(0).strip()
    if t in L1 or len(t) < 2 or not re.search(r'[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]', t): continue
    if KOD.search(t): continue
    if re.search(r'[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]', t) and len(re.findall(r'[A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű]{2,}', t)) >= 1: out.append(t)
out = list(dict.fromkeys(out))
json.dump(out, open('hu_szakaszok2.json', 'w'), ensure_ascii=False, indent=0)
print(len(out), sum(len(x) for x in out))
