# H004a – a Céghálók bal oldali rétegpaneljén magyarul maradt szavak fordítása (EN/DE/FR, nyilvános és belső)
import sys
R = sys.argv[1]
T = {'en': [("RNEV={helyi:'helyi (≤ 1 km)'", "RNEV={helyi:'local (≤ 1 km)'"), ("'— folytonos':'— szaggatott'", "'— solid':'— dashed'")],
     'de': [("RNEV={helyi:'helyi (≤ 1 km)'", "RNEV={helyi:'lokal (≤ 1 km)'"), ("'— folytonos':'— szaggatott'", "'— durchgezogen':'— gestrichelt'")],
     'fr': [("RNEV={helyi:'helyi (≤ 1 km)'", "RNEV={helyi:'local (≤ 1 km)'"), ("'— folytonos':'— szaggatott'", "'— continu':'— pointillé'")]}
for root in ('hallo-budapest', 'hallo-budapest_belso'):
    for lang, rules in T.items():
        f = f'{R}/{root}/{lang}/index.html'; s = open(f, encoding='utf-8').read()
        for a, b in rules:
            assert s.count(a) == 1, (f, a, s.count(a)); s = s.replace(a, b)
        open(f, 'w', encoding='utf-8').write(s); print('ok', f)
