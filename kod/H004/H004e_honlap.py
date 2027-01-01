# H004e – a honlap számai a javított 1931-es tulajdonostípussal (H004b): cég→magán / magán→cég 1931–33, a cégtulajdon aránya a paneleken,
#          a cégsorhoz köthető cégtulajdonú házak aránya; + a 1931-es rácsok (H004d)
import sys, shutil
R, RACS = sys.argv[1], sys.argv[2]
NUM = {'hu': [('cégtől magánszemélyhez 332, magánszemélytől céghez 258', 'cégtől magánszemélyhez 297, magánszemélytől céghez 262'),
              ('4 079 ház 6,4–8,1%-a', '4 079 ház 6,4–7,1%-a'), ('9 871 ház 6,6–8,7%-a', '9 871 ház 6,6–7,7%-a'), ('csak 16–24%-a köthető', 'csak 16–26%-a köthető')],
       'en': [('332 houses passed from companies to private persons and 258', '297 houses passed from companies to private persons and 262'),
              ('6.4–8.1% were company-owned', '6.4–7.1% were company-owned'), ('and 6.6–8.7% of the 9,871', 'and 6.6–7.7% of the 9,871'), ('only 16–24% of company-owned', 'only 16–26% of company-owned')],
       'de': [('gingen 332 Häuser von Firmen an Privatpersonen und 258', 'gingen 297 Häuser von Firmen an Privatpersonen und 262'),
              ('waren 6,4–8,1 % in Firmenbesitz', 'waren 6,4–7,1 % in Firmenbesitz'), ('identifizierbaren 6,6–8,7 %', 'identifizierbaren 6,6–7,7 %'), ('nur 16–24 % der Firmenhäuser', 'nur 16–26 % der Firmenhäuser')],
       'fr': [('332 maisons sont passées d’entreprises à des particuliers et 258', '297 maisons sont passées d’entreprises à des particuliers et 262'),
              ('6,4–8,1 % appartenaient', '6,4–7,1 % appartenaient'), ('et 6,6–8,7 % des 9', 'et 6,6–7,7 % des 9'), ('seules 16–24 % des maisons', 'seules 16–26 % des maisons')]}
for root in ('hallo-budapest', 'hallo-budapest_belso'):
    for lang, rules in NUM.items():
        f = f'{R}/{root}/index.html' if lang == 'hu' else f'{R}/{root}/{lang}/index.html'
        s = open(f, encoding='utf-8').read()
        for a, b in rules:
            c = s.count(a)
            assert c == 1, (f, a, c); s = s.replace(a, b)
        open(f, 'w', encoding='utf-8').write(s); print('ok', f)
import os; os.makedirs(f'{R}/hallo-budapest/data/racs', exist_ok=True)
for m in (50, 100, 200, 500): shutil.copy(f'{RACS}/haz31_{m}.json', f'{R}/hallo-budapest/data/racs/haz31_{m}.json')
