"""B009 – a Bűnös város adatfájl bővítése: 1919-es szerep (p[10]) és munkahely/intézmény (p[11]) a B008 alapján."""
import json, csv
D = json.load(open('/home/claude/b005/bunos_varos.json', encoding='utf-8'))
W = {r['ugy_id']: r for r in csv.DictReader(open('/home/claude/b008/out/B008_ugy_szerep_munkahely.csv', encoding='utf-8-sig'))}
SZEREP = ['vöröskatona', 'vörösőr', 'különítményes (Cserny, Szamuely, Bandl)', 'házbizalmi', 'munkástanácstag',
          'üzemi vezető (termelőbiztos, üzemi bizalmi)', 'szakszervezeti bizalmi', 'politikai megbízott, nyomozó', 'forradalmi törvényszék',
          'népbiztossági alkalmazott', 'iskola, közoktatás', 'pártszervező, agitátor', 'egyéb 1919-es']
MUNK = ['']; mi = {'': 0}; n_s = n_m = 0
for p in D['p']:
    w = W.get(str(p[7]))
    s = SZEREP.index(w['szerep_1919']) if w and w['szerep_1919'] in SZEREP else -1
    m = w['munkahely_intezmeny'] if w else ''
    if m not in mi: mi[m] = len(MUNK); MUNK.append(m)
    p += [s, mi[m]]; n_s += s >= 0; n_m += bool(m)
D['szerep'] = SZEREP; D['munk'] = MUNK
json.dump(D, open('bunos_varos.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('pont', len(D['p']), 'szereppel', n_s, 'munkahellyel', n_m)
