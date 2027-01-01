# H002 – a honlap Cégek → Változások részének frissítése a H001-es (javított) cégnév-konkordancia számaira
import json, sys, glob
R = {  # nyelv: [(régi, új, várt db)]
 'hu': [('8 628 névalakból 7 702 cég lett; ebből 427 kapcsolódik', '8 628 névalakból 7 646 cég lett; ebből 426 kapcsolódik', 1),
        ('egységesítése után 7 702 cég, ebből 427 köthető', 'egységesítése után 7 646 cég, ebből 426 köthető', 1),
        ('aránya 1929-ben 74%, 1933-ban 64%', 'aránya 1929-ben 72%, 1933-ban 64%', 1),
        ('135-ről 322-re nő', '135-ről 324-re nő', 1)],
 'en': [('8,628 name forms became 7,702 companies; 427 of them', '8,628 name forms became 7,646 companies; 426 of them', 1),
        ('names 7,702 firms, of which 427 can', 'names 7,646 firms, of which 426 can', 1),
        ('was 74% in 1929 and 64% in 1933', 'was 72% in 1929 and 64% in 1933', 1),
        ('rise from 135 to 322 between', 'rise from 135 to 324 between', 1)],
 'de': [('8.628 Namensformen 7.702 Firmen; 427 davon', '8.628 Namensformen 7.646 Firmen; 426 davon', 1),
        ('Firmennamen 7.702 Firmen, davon 427 mit', 'Firmennamen 7.646 Firmen, davon 426 mit', 1),
        ('betrug 1929 74 % und 1933 64 %', 'betrug 1929 72 % und 1933 64 %', 1),
        ('von 135 auf 322, Personen', 'von 135 auf 324, Personen', 1)],
 'fr': [('8 628 formes de nom donnent 7 702 sociétés ; 427 sont', '8 628 formes de nom donnent 7 646 sociétés ; 426 sont', 1),
        ('sociales 7 702 entreprises, dont 427 reliables', 'sociales 7 646 entreprises, dont 426 reliables', 1),
        ('de 74 % en 1929 et de 64 % en 1933', 'de 72 % en 1929 et de 64 % en 1933', 1),
        ('de 135 à 322 entre', 'de 135 à 324 entre', 1)],
}
# belső változat: munkaszám-hivatkozás kiegészítése
RB = {'hu': [('egységesítettük (179):', 'egységesítettük (179, H001):', 1)], 'en': [('harmonised (179):', 'harmonised (179, H001):', 1)],
      'de': [('vereinheitlicht (179):', 'vereinheitlicht (179, H001):', 1)], 'fr': [('harmonisés (179) :', 'harmonisés (179, H001) :', 1)]}
RB2 = (' (164, 179)</dd>', ' (164, 179, H001)</dd>', 1)
for root in ('../08_honlap/hallo-budapest', '../08_honlap/hallo-budapest_belso'):
    for lang in ('hu', 'en', 'de', 'fr'):
        f = f'{root}/index.html' if lang == 'hu' else f'{root}/{lang}/index.html'
        s = open(f, encoding='utf-8').read()
        rules = R[lang] + (RB[lang] + [RB2] if root.endswith('_belso') else [])
        for a, b, n in rules:
            c = s.count(a)
            if c != n: sys.exit(f'HIBA {f}: „{a}” {c}× (várt {n})')
            s = s.replace(a, b)
        open(f, 'w', encoding='utf-8').write(s); print('ok', f, len(rules))
# adat: cegek_attekintes.json
A = json.load(open('../08_honlap/hallo-budapest/data/cegek_attekintes.json', encoding='utf-8'))
H = json.load(open('../10_halozat/H001b_evek_egyseges.json')); S = json.load(open('../10_halozat/H001_stat.json'))
n = 0
for y, v in H.items():
    if y in A['kozjegyzoi']['evek']: A['kozjegyzoi']['evek'][y].update(v); n += 1
A['kozjegyzoi']['egyseges'] = dict(nevkulcs=S['ceg_kulcs_164'], ceg=S['egyseges_ceg'], cm1921=S['cm1921_kapcsolt'])
json.dump(A, open('../08_honlap/hallo-budapest/data/cegek_attekintes.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('json évek frissítve:', n, A['kozjegyzoi']['egyseges'])
