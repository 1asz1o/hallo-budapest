# H004b – az 1931-es házjegyzék (174) tulajdonostípusának javítása: az „-rt” végű személynevek (Albert, Róbert, Schubert, Hubert,
#          Ruppert …) nem cégek. A cégjelölés „rt” csak önálló szóként (vagy „r.-t”, „r. t.”, „r-t” alakban) számít.
#          Minden más oszlop változatlan; a javítás előtti tábla: 174_hazjegyzek_1931_eredeti.csv
import csv, re, sys, json, collections
src, dst = sys.argv[1], sys.argv[2]
L = 'a-záéíóöőúüűäöüß'
CEG = re.compile(r'(r\.\s*-?\s*t\b|(?<![' + L + r'])r\s*-\s*t\b|(?<![' + L + r'])rt\b|részv|kft|társaság|vállalat|bank|takarék|bérház|szövetkezet|egyesült)')
KOZT = re.compile(r'(sz[ée]k\.?\s*f[őo]v|székesf|szfőv|főv\.|főváros|kincstár|ipartest|hitbizom|testület|állam|egyház|hitközség|rend\b|zárda|plébánia|alap\b|alapítvány|egylet|egyesület|szövetség|egyetem|intézet|kórház|kamara|társulat|község|minisztérium|káptalan|püspök|hitbizomány)')
def tipus(n):
    k = (n or '').lower()
    if CEG.search(k): return 'ceg'
    if KOZT.search(k): return 'kozt'
    return 'magan'
rows = list(csv.DictReader(open(src, encoding='utf-8-sig'), delimiter=';')); cols = list(rows[0].keys())
ch = collections.Counter(); minta = collections.defaultdict(list)
for r in rows:
    if r['tetel_tipus'] != 'ingatlan' or not r['tulajdonos_nev']: continue
    t = tipus(r['tulajdonos_nev'])
    if t != r['tulajdonos_tipus']:
        k = f"{r['tulajdonos_tipus']}→{t}" + (' (gyanús sor)' if r['nev_gyanus'] == 'True' else ''); ch[k] += 1
        if len(minta[k]) < 12: minta[k].append(r['tulajdonos_nev'][:80])
        r['tulajdonos_tipus'] = t
with open(dst, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, cols, delimiter=';'); w.writeheader(); w.writerows(rows)
I = [r for r in rows if r['tetel_tipus'] == 'ingatlan' and r['tulajdonos_nev']]
S = dict(valtozas=dict(ch), minta=minta, tipusok_uj=dict(collections.Counter(r['tulajdonos_tipus'] for r in I)))
json.dump(S, open('H004b_stat.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in S.items() if k != 'minta'}, ensure_ascii=False))
