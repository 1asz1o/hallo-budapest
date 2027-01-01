# N021 – utcanevek egységes írásmódja: a közterület-jelölő szó kötőjel nélkül, külön szóként, mai helyesírással
# „Kazinczy-utcza” → „Kazinczy utca”, „Váci-ut” → „Váci út”, „Lipót-krt” → „Lipót körút”, „Terézkörút” → „Teréz körút”
# A név belsejét (pl. Bajcsy-Zsilinszky, Ferencz, Váczi) nem bántja; a nyers OCR-alak külön oszlopban megmarad.
import re
TIPUS = [  # (minta a név végén, egységes alak) – hosszabbak előre
    (r'sug[aá]r[uú]tja', 'sugárútja'), (r'sug[aá]r[uú]t', 'sugárút'),
    (r'k[öo]r[uú]tja', 'körútja'), (r'k[öo]r[uú]t|krt\.?', 'körút'),
    (r'[uú]tja', 'útja'), (r'utcz?a|ucca|u\.?', 'utca'), (r'[uú]t', 'út'),
    (r't[eé]re', 'tere'), (r't[eé]r', 'tér'), (r'k[öo]z', 'köz'), (r'fasor', 'fasor'), (r'sor', 'sor'),
    (r'rakpart|rkp\.?', 'rakpart'), (r's[eé]t[aá]ny', 'sétány'), (r'l[eé]pcs[őö]', 'lépcső'),
    (r'd[űüu]l[őö]', 'dűlő'), (r'park', 'park'), (r'part', 'part'), (r'liget', 'liget'), (r'udvar', 'udvar'), (r'átjáró', 'átjáró'),
]
RAGASZT = {'körút': 'körút', 'körútja': 'körútja', 'utca': 'utcza|utca', 'tér': 'tér', 'tere': 'tere', 'út': 'út', 'útja': 'útja'}
RAGASZTHATO = set(RAGASZT)   # kötőjel/szóköz nélkül hozzátapadva is felismerjük
def egysegesit(s):
    if s is None or str(s).strip() in ('', 'nan', 'None'): return s
    t = re.sub(r'\s+', ' ', str(s)).strip().rstrip('.,;')
    t = re.sub(r'^(?:[IVX]{1,4}|L|IL)[.,„]\s+', '', t)          # elöl álló kerületjel („I, Mihály utca”, „VI, Botond-utca”)
    for minta, uj in TIPUS:
        m = re.match(r'^(.*?\S)\s*[-–_]\s*(?:' + minta + r')$', t, re.I) or re.match(r'^(.*?\S)\s+(?:' + minta + r')$', t, re.I)
        if not m and uj in RAGASZTHATO:
            m = re.match(r'^(.*?[a-záéíóöőúüű]{3})(' + RAGASZT[uj] + r')$', t)
        if m:
            nev = m.group(1).rstrip('-–_ ')
            t = nev + ' ' + uj
            return t[:1].upper() + t[1:]
    return t
if __name__ == '__main__':
    for x in ['Dorogi utcza', 'Csévi-ut', 'Lipót-krt', 'Terézkörút', 'Szent Gellért-tér', 'Újpest, Árpád-út', 'I, Mihály utca',
              'kalotaszeg utca', 'Bajcsy Zsilinszky-út', 'Nagy Lajos király-útja', 'Ajtósi Dürer-sor', 'Szilágyi Erzsébet-fasor',
              'Gróf Bethlen István bástya-sétány', 'Halász-bástya', 'József-rkp', 'Filatori-dülő', 'Fhg Sándor-u', 'Hantos-ut',
              'Sasad', 'Kerület', 'Szent Margit sziget', 'Rókushegyi-lépcső', 'Mérleg-utca', 'Egyetemtér', 'Fő-utca', 'Hungária-körút',
              'Szent Domonkos-utca, volt Bálint-a', 'Vizafogó-védgát', 'Széchenyi emlék-ut']:
        print(f'{x:40s} → {egysegesit(x)}')

JELLEG = ['sugárútja', 'sugárút', 'körútja', 'körút', 'útja', 'utca', 'út', 'tere', 'tér', 'köz', 'fasor', 'sor', 'rakpart', 'part',
          'sétány', 'lépcső', 'dűlő', 'park', 'liget', 'udvar', 'átjáró', 'sziget']
def bont(s):
    """egységes alak → (név, közterület jellege); jelleg nélkül ('', ha helynév, pl. „Remetehegy”)"""
    t = egysegesit(s)
    if t is None or str(t).strip() in ('', 'nan', 'None'): return t, None, None
    for j in JELLEG:
        if t.endswith(' ' + j): return t, t[: -len(j) - 1], j
    return t, t, ''
