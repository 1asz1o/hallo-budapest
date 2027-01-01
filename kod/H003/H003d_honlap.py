# H003d – a Hálózatkutatás fül cseréje mind a 8 oldalon + a H001 v2 számai (cégszám, Cégmutató, 1938/39) + adatfájlok
import re, sys, json, shutil, os
R = sys.argv[1] if len(sys.argv) > 1 else 'site2'      # a honlap két mappáját tartalmazó munkamappa
H001 = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/h001/out/'
exec(open('H003c_szovegek.py', encoding='utf-8').read())
S = json.load(open('out/H003_stat.json', encoding='utf-8'))
NUM = {  # H001 v2: 7 646 → 7 581 cég, 426 → 436 Cégmutató, 1938: 135 → 136, 1939: 324 → 325
 'hu': [('névalakból 7 646 cég', 'névalakból 7 581 cég'), ('után 7 646 cég', 'után 7 581 cég'), ('ebből 426 kapcsolódik', 'ebből 436 kapcsolódik'), ('ebből 426 köthető', 'ebből 436 köthető'), ('135-ről 324-re nő', '136-ról 325-re nő')],
 'en': [('7,646 companies', '7,581 companies'), ('7,646 firms', '7,581 firms'), ('426 of them', '436 of them'), ('of which 426 can', 'of which 436 can'), ('from 135 to 324', 'from 136 to 325')],
 'de': [('Namensformen 7.646 Firmen', 'Namensformen 7.581 Firmen'), ('Firmennamen 7.646 Firmen', 'Firmennamen 7.581 Firmen'), ('426 davon', '436 davon'), ('davon 426 mit', 'davon 436 mit'), ('von 135 auf 324', 'von 136 auf 325')],
 'fr': [('7 646 sociétés', '7 581 sociétés'), ('7 646 entreprises', '7 581 entreprises'), ('; 426 sont', '; 436 sont'), ('dont 426 reliables', 'dont 436 reliables'), ('de 135 à 324', 'de 136 à 325')]}
FOOT = {'hu': ('Részletek: 051–054.', 'Részletek: 051–054, H001, H003.'), 'en': ('Details: 051–054.', 'Details: 051–054, H001, H003.'),
        'de': ('Einzelheiten: 051–054.', 'Einzelheiten: 051–054, H001, H003.'), 'fr': ('Détails : 051–054.', 'Détails : 051–054, H001, H003.')}
for root in (R + '/hallo-budapest', R + '/hallo-budapest_belso'):
    belso = root.endswith('_belso')
    for lang in ('hu', 'en', 'de', 'fr'):
        f = f'{root}/index.html' if lang == 'hu' else f'{root}/{lang}/index.html'
        s = open(f, encoding='utf-8').read()
        P = '' if lang == 'hu' else '../'
        a = s.index('r.innerHTML=`<h2>', s.index('async function viewCegek'))
        t = s.index('<h4>', s.index('056_abra1_foldrajzi_proba.png', a))
        s = s[:a] + HEAD[lang].replace('{P}', P).replace('{B1}', ' (H001)' if belso else '') + s[t:]
        end = s.index("r.querySelectorAll('img')", a)
        i3 = s.index('053_abra3_elithalo_cegnevekkel.png', a); f0 = s.rindex('<h4>', a, i3)
        i4 = s.index('054_abra1_nagyuzem_kornyezet_kulso.png', a); f1 = s.rindex('<h4>', a, i4)
        assert f0 < f1 < end
        s = s[:f0] + FIG[lang].replace('{P}', P) + s[f1:]
        end = s.index("r.querySelectorAll('img')", a)
        blk, n = re.subn(r'\(150( [^)]{3,15})\)', lambda m: f"({S['szemely_megnevezett']}{m.group(1)})", s[a:end])
        assert n == 1, (f, n)
        s = s[:a] + blk + s[end:]
        if belso:
            o, nn = FOOT[lang]; assert s.count(o) == 1, (f, o); s = s.replace(o, nn)
        for o, nn in NUM[lang]:
            c = s.count(o)
            if c != 1: sys.exit(f'HIBA {f}: „{o}” {c}×')
            s = s.replace(o, nn)
        end = s.index("r.querySelectorAll('img')", a)
        assert '053_abra' not in s[a:end] and '056_abra1' not in s[a:end]
        open(f, 'w', encoding='utf-8').write(s); print('ok', f)
D = R + '/hallo-budapest/'
for fn in ('cegek_halo.json', 'cegek_geo.json'): shutil.copy('out/' + fn, D + 'data/' + fn)
os.makedirs(D + 'img', exist_ok=True)
for fn in ('H003_abra1_foldrajzi_proba.png', 'H003_abra2_szemely_ceg_haz.png', 'H003_abra3_ceg_osszefonodas.png'): shutil.copy('out/' + fn, D + 'img/' + fn)
A = json.load(open(D + 'data/cegek_attekintes.json', encoding='utf-8'))
H = json.load(open(H001 + 'H001b_evek_egyseges.json')); H1 = json.load(open(H001 + 'H001_stat.json'))
for y, v in H.items():
    if y in A['kozjegyzoi']['evek']: A['kozjegyzoi']['evek'][y].update(v)
A['kozjegyzoi']['egyseges'] = dict(nevkulcs=H1['ceg_kulcs_164'], ceg=H1['egyseges_ceg'], cm1921=H1['cm1921_kapcsolt'])
json.dump(A, open(D + 'data/cegek_attekintes.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(A['kozjegyzoi']['egyseges'])
