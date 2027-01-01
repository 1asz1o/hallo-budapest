# a 200–203-as fordítási listák újraalkalmazása: kulcs = a honlap aktuális szövegszakasza (pontos egyezés vagy egyértelmű kezdőrész)
import json, re, sys
exec(open('kinyer.py').read().split("# a <style> blokkokat kihagyjuk")[0].replace("s = open(SRC", "s = ''#"))
s = open('/home/claude/work/site/index.html', encoding='utf-8').read(); R = sorted(set(m.group(0).strip() for m in RUN.finditer(s)))
def T_of(fn):
    src = open(fn, encoding='utf-8').read(); g = {}; exec(src.split('\nR = ')[0].split('\nmaradt = ')[0].split('\nimport re\nexec')[0], g); return g['T']
for l_i, l in enumerate(['en', 'fr', 'de'], 1):
    M = json.load(open(f'{l}.json')); uj = 0; hiba = []
    for fn in sys.argv[1:]:
        for t in T_of(fn):
            hits = [r for r in R if r == t[0]] or [r for r in R if r.startswith(t[0])]
            if len(hits) != 1: hiba.append((fn, t[0][:40], len(hits))); continue
            if M.get(hits[0]) != t[l_i]: M[hits[0]] = t[l_i]; uj += 1
    json.dump(M, open(f'{l}.json', 'w'), ensure_ascii=False, indent=0); print(l, 'új/javított kulcs:', uj, 'nem illeszkedő:', hiba[:6])
