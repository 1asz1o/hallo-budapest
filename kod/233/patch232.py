# 232 – a részvénytársasági adatok cseréje a kézi átírásra: adatfájl (JSON, CSV), szöveg, továbbélési ábra, jelölőfelirat – 4 nyelv
import json, csv, re
S = '/home/claude/fs/srv/'
canon = json.load(open('/home/claude/fs/rt232/rt_kanonikus_232.json'))
TOV = json.load(open('/home/claude/fs/rt232/rt_tovabbeles_osszesites_232.json'))
VH = json.load(open('/home/claude/fs/rt232/tozsde_visszahivas_232.json'))['visszahivas']
AG = ['Pénzintézet','Egyéb ipar','Bánya, petróleum','Közlekedés','Malom-, sör-, cukor-, élelmiszeripar','Vas-, gép-, villamossági ipar','Építőipar','Kereskedelem, vegyes','Biztosító','Nyomdaipar']
YRS = ['1906','1907','1908','1909']
# 1) adatfájl – a honlap meglévő szerkezetében
tet = []
for c in canon:
    h, hf = None, -1
    for k, f in (('tk1906', 0), ('cm1921', 1)):
        if c.get(k) and c[k].get('lon') is not None: h, hf = c[k], f; break
    ev = {y: [v.get('toke'), v.get('oszt_pct'), v.get('folyo')] for y, v in c['ev'].items()}
    x = {'t': [int(c['_1917']), int(c['_1929']), int(c['_1936']), int(c['_1941'])]}
    if c.get('vezetok'): x['v'] = c['vezetok']
    if c.get('hazak'): x['h'] = {y: [d['n'], d['ker']] for y, d in c['hazak'].items()}
    if c.get('tozsde'): x['z'] = [c['tozsde']['nev'], c['tozsde']['jegyzes'], c['tozsde']['megszunes']]
    tet.append([h['lon'] if h else None, h['lat'] if h else None, c['nev'], c['ag'], c['alapitas'], h['cim'] if h else None, hf, ev, x])
D = {'forras': 'Budapest Székesfőváros Statisztikai Közleményei 41., 45., 47., 50. kötet (a budapesti részvénytársaságok 1906–1909), 2. tábla; teljes kézi átírás, a nyomtatott rész- és főösszegekkel ellenőrizve',
     'mezok': ['lon','lat','nev','agazat','alapitas','cim','hely_forras','ev','tovabb'], 'agazatok': AG, 'hely_forras': ['telefonkönyv 1906','Cégmutató 1921'],
     'ev_mezok': ['reszvenytoke_korona','osztalek_pct','folyo_evi_eredmeny_korona'],
     'tovabb_mezok': {'t': 'kimutatható: [1917/21, 1929+, 1936+, 1941+] (0/1)', 'v': 'vezetők a telefonkönyvben [év, név, szerep]', 'h': 'házak a házjegyzékben {év: [házak száma, {kerület: n}]}', 'z': 'Tőzsdemúzeum: [név, [első, utolsó jegyzett év], megszűnés]'},
     'tovabbeles': TOV, 'tetelek': tet}
json.dump(D, open(S + 'data/reszvenytarsasagok_1906_1909.json', 'w'), ensure_ascii=False, separators=(',', ':'))
with open(S + 'data/reszvenytarsasagok_1906_1909.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, delimiter=';')
    hd = ['nev','agazat','alapitas','cim_1906_vagy_1921','hely_forras']
    for y in YRS: hd += [f'sorszam_{y}', f'reszvenyek_szama_{y}', f'befizetes_reszvenyenkent_{y}', f'toke_{y}', f'osztalek_reszvenyenkent_{y}', f'osztalek_pct_{y}', f'osztalek_osszesen_{y}', f'athozat_{y}', f'folyo_evi_eredmeny_{y}', f'merleg_szerinti_eredmeny_{y}']
    hd += ['kimutathato_1917_21','kimutathato_1929_utan','kimutathato_1936_utan','kimutathato_1941_utan','hazak_1926','hazak_1933','vezetok_telefonkonyvben','tozsde_nev','tozsde_jegyzes_elso','tozsde_jegyzes_utolso','tozsde_megszunes']
    w.writerow(hd)
    for c, t in zip(canon, tet):
        r = [c['nev'], AG[c['ag']], c['alapitas'], t[5] or '', D['hely_forras'][t[6]] if t[6] >= 0 else '']
        for y in YRS:
            v = c['ev'].get(y, {})
            r += ['' if v.get(k) is None else v[k] for k in ('no','db','befiz','toke','oszt_k','oszt_pct','osztalek','athozat','folyo','merleg')]
        z = c.get('tozsde') or {}
        r += [int(c['_1917']), int(c['_1929']), int(c['_1936']), int(c['_1941']), c.get('hazak', {}).get('1926', {}).get('n', 0), c.get('hazak', {}).get('1933', {}).get('n', 0),
              '; '.join(f'{a[1]} ({a[2]}, {a[0]})' for a in c.get('vezetok', [])), z.get('nev', ''), (z.get('jegyzes') or ['', ''])[0], (z.get('jegyzes') or ['', ''])[1], z.get('megszunes') or '']
        w.writerow(r)
print('adatfájl', len(tet), 'helyhez kötött', sum(t[0] is not None for t in tet))
# 2) számok a szöveghez
TB = {(r['csoport'], r['kategoria']): r for r in TOV['tablazat']}
P = lambda a, b, k: round(TB[(a, b)][k] / TB[(a, b)]['n'] * 100)
N = len(canon); N4 = sum(len(c['ev']) == 4 for c in canon)
NT = sum(t[6] == 0 for t in tet); NC = sum(t[6] == 1 for t in tet)
pc = lambda k: round(100 * VH[k][0] / VH[k][1])
ny = {y: sum(y in c['ev'] for c in canon) for y in YRS}
hz = {ev: (sum(ev in c.get('hazak', {}) for c in canon), sum(c['hazak'][ev]['n'] for c in canon if ev in c.get('hazak', {}))) for ev in ('1926', '1933')}
nv = sum(bool(c.get('vezetok')) for c in canon); lv = sum(len(c.get('vezetok', [])) for c in canon)
vy = {y: sum(1 for c in canon for v in c.get('vezetok', []) if v[0] == y) for y in (1906, 1917)}
ntz = sum(bool(c.get('tozsde')) for c in canon)
print(N, N4, NT, NC, ny, hz, nv, lv, vy, ntz, {k: pc(k) for k in VH})
A = dict(N=N, N4=N4, NT=NT, NC=NC, NL=NT+NC, y6=ny['1906'], y7=ny['1907'], y8=ny['1908'], y9=ny['1909'], h26c=hz['1926'][0], h26=hz['1926'][1], h33c=hz['1933'][0], h33=hz['1933'][1],
         nv=nv, lv=lv, v06=vy[1906], v17=vy[1917], ntz=ntz, v29=pc('1929'), v36=pc('1936'), v41=pc('1941'), n36=VH['1936'][1],
         s17=P('ossz','mind','1917'), s29=P('ossz','mind','1929'), s36=P('ossz','mind','1936'), s41=P('ossz','mind','1941'), big=P('toke','nagy','1936'), small=P('toke','kicsi','1936'),
         ny=P('agazat','Nyomdaipar','1936'), el=P('agazat','Malom-, sör-, cukor-, élelmiszeripar','1936'), pe=P('agazat','Pénzintézet','1936'), va=P('agazat','Vas-, gép-, villamossági ipar','1936'),
         eg=P('agazat','Egyéb ipar','1936'), ke=P('agazat','Kereskedelem, vegyes','1936'))
json.dump(A, open('/home/claude/fs/rt232/szovegszamok_232.json', 'w'), indent=1)
