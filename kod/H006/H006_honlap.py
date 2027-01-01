# H006 – a honlap szövegei és az 1931-es rácsok frissítése a többszörös kapcsolások kiszűrése után (4 nyelv × nyilvános/belső)
import sys, shutil, os
S = sys.argv[1]; RACS = sys.argv[2]
R = {'': [('a biztosan kapcsolt házak 29%-ánál', 'a biztosan kapcsolt házak 25%-ánál', 1),
          ('kerületenként 23% (IV.) és 32% (X.) között', 'kerületenként 20% (III.) és 28% (VII.) között', 1),
          ('cégtől magánszemélyhez 297, magánszemélytől céghez 262 ház', 'cégtől magánszemélyhez 214, magánszemélytől céghez 159 ház', 1),
          ('Két év alatt 29% váltás magas', 'Két év alatt 25% váltás magas', 2),
          ('1931–1933 között 27%-ban', '1931–1933 között 24%-ban', 1),
          ('ahol a helyrajzi szám mellett a házszám is egyezik', 'ahol a helyrajzi szám mellett a házszám is egyezik, és az 1933-as házhoz egyetlen 1931-es tétel tartozik', 2)],
     'en/': [('29% of the securely linked houses', '25% of the securely linked houses', 1),
             ('between 23% (IV) and 32% (X)', 'between 20% (III) and 28% (VII)', 1),
             ('297 houses passed from companies to private persons and 262 from', '214 houses passed from companies to private persons and 159 from', 1),
             ('29% change in two years', '25% change in two years', 2),
             ('in 27% of cases between 1931 and 1933', 'in 24% of cases between 1931 and 1933', 1),
             ('only houses where the house number matches as well as the lot number', 'only houses where the house number matches as well as the lot number and a single 1931 entry is linked to the 1933 house', 2)],
     'de/': [('29 % der sicher verknüpften', '25 % der sicher verknüpften', 1),
             ('zwischen 23 % (IV.) und 32 % (X.)', 'zwischen 20 % (III.) und 28 % (VII.)', 1),
             ('gingen 297 Häuser von Firmen an Privatpersonen und 262 von', 'gingen 214 Häuser von Firmen an Privatpersonen und 159 von', 1),
             ('29 % Wechsel in zwei Jahren', '25 % Wechsel in zwei Jahren', 2),
             ('zwischen 1931 und 1933 in 27 %', 'zwischen 1931 und 1933 in 24 %', 1),
             ('auch die Hausnummer übereinstimmt', 'auch die Hausnummer übereinstimmt und dem Haus von 1933 nur ein einziger Eintrag von 1931 zugeordnet ist', 2)],
     'fr/': [('29 % des maisons reliées', '25 % des maisons reliées', 1),
             ('entre 23 % (IVe) et 32 % (Xe)', 'entre 20 % (IIIe) et 28 % (VIIe)', 1),
             ('297 maisons sont passées d’entreprises à des particuliers et 262 de', '214 maisons sont passées d’entreprises à des particuliers et 159 de', 1),
             ('29 % de changements en deux ans', '25 % de changements en deux ans', 2),
             ('27 % des cas entre 1931 et 1933', '24 % des cas entre 1931 et 1933', 1),
             ('dont le numéro coïncide en plus du numéro cadastral', 'dont le numéro coïncide en plus du numéro cadastral et auxquelles un seul article de 1931 est rattaché', 2)]}
for d in ('hallo-budapest', 'hallo-budapest_belso'):
    for l, L in R.items():
        f = f'{S}/{d}/{l}index.html'; s = open(f, encoding='utf-8').read()
        for a, b, n in L:
            c = s.count(a)
            assert c == n, (f, a, c); s = s.replace(a, b)
        open(f, 'w', encoding='utf-8').write(s); print('ok', f)
    if os.path.isdir(f'{S}/{d}/data/racs'):
        for m in (50, 100, 200, 500): shutil.copy(f'{RACS}/haz31_{m}.json', f'{S}/{d}/data/racs/haz31_{m}.json')
