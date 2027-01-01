# H003e – a beépített adatértelmező modul forrásleírásában a közjegyzői sor sora az új hálózathoz igazítva
import re, glob, sys
R = sys.argv[1] if len(sys.argv) > 1 else 'site2'
NEW = {'hu': '- BFL közjegyzői okiratok 1925–1935 (4 722 okirat a teljes 1920–1944-es sorból, Hungaricana) – cégjegyzők, cégek, egységesített cégnevekkel; a cégek székhelye 2 008-ból 567-nél azonosított (telefonkönyv 1929, Cégmutató 1921).',
       'en': '- BFL notarial deeds 1925–1935 (4,722 deeds from the full 1920–1944 series, Hungaricana) – signatories, firms, with standardised firm names; the head office was identified for 567 of 2,008 firms (phonebook 1929, Cégmutató 1921).',
       'de': '- Notarielle Urkunden des BFL 1925–1935 (4.722 Urkunden aus der vollständigen Reihe 1920–1944, Hungaricana) – Zeichnungsberechtigte, Firmen, mit vereinheitlichten Firmennamen; der Sitz wurde bei 567 von 2.008 Firmen ermittelt (Telefonbuch 1929, Cégmutató 1921).',
       'fr': '- Actes notariés des BFL 1925–1935 (4 722 actes de la série complète 1920–1944, Hungaricana) – signataires, entreprises, aux raisons sociales harmonisées ; le siège a été identifié pour 567 entreprises sur 2 008 (annuaire 1929, Cégmutató 1921).'}
PAT = {'hu': r'\n- BFL közjegyzői okiratok 1925–1935 \([^\n]*\n', 'en': r'\n- BFL notarial deeds 1925–1935 \([^\n]*\n',
       'de': r'\n- Notarielle Urkunden des BFL 1925–1935 \([^\n]*\n', 'fr': r'\n- Actes notariés des BFL 1925–1935 \([^\n]*\n'}
for root in (R + '/hallo-budapest', R + '/hallo-budapest_belso'):
    for lang in PAT:
        f = f'{root}/index.html' if lang == 'hu' else f'{root}/{lang}/index.html'
        s = open(f, encoding='utf-8').read()
        s, n = re.subn(PAT[lang], '\n' + NEW[lang] + '\n', s); assert n == 1, (f, n)
        open(f, 'w', encoding='utf-8').write(s); print('ok', f)
