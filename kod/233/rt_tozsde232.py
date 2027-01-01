# 232 – Tőzsdemúzeum: a jelöltek kézi átnézése (téves párosítások kizárása), független továbbélési bizonyíték és a kapcsolás visszahívása
import json
F = '/home/claude/fs/rt232/rt_kanonikus_232.json'
canon = json.load(open(F)); J = json.load(open('/home/claude/fs/rt232/tm_jeloltek_232.json'))
# kézi átnézés: a jelölt NEM ugyanaz a társaság (név szerint, hogy a sorszámeltolódás ne számítson)
REJ = {'Általános bank r.-t.','Bpest-Terézvárosi bank r.-t.','Magy. ált. bank és ingatl. r.-t.','Bpesti kereskedők bankja r.-t.','Magyar bankegyesület r.-t.',
       'Budapesti helyi érdekü vasutak r.-t.','Budapest-budafoki h. é. vill. vasuti r.-t.','Magyar fakereskedelmi r.-t.','Esztergomvidéki kőszénbánya r.-t.',
       'Magnezit ipar és bányászati r-t.','Magyar paszomány- és szalagárúgyár r.-t.','Magyar textil festőgyár r.-t.','Magyar halconservgy. és halkereskedelmi r.-t.',
       '„Magyar föld" r.-t.','Szt. Lukácsfürdő kútvállalat r.-t.','Mercur bank- és váltóüzlet r.-t.','„Unio" bank r.-t.','Bpesti keresk. és közg. bank r.-t.',
       'Bpest székesfővárosi t.-p. r.-t.','Budapest IV. kerületi t.-p.','Budapestvidéki vill. közúti vasut r.-t.','Magyar földbérlő r.-t.'}
# egyes jelöltlisták részben téves tételei
DROP = {'Budapesti bank r.-t.': 'Budapesti Bankegyesület'}
names = {c['nev'] for c in canon}
assert REJ <= names, REJ - names
for c in canon: c.pop('tozsde', None)
n = 0
for j in J:
    c = canon[j['i']]; assert c['nev'] == j['nev']
    if c['nev'] in REJ: continue
    ar = [a for a in j['ar'] if not (c['nev'] in DROP and a[0].startswith(DROP[c['nev']]))]
    kib = [k for k in j['kib'] if not (c['nev'] in DROP and k[0].startswith(DROP[c['nev']]))]
    yrs = [y for a in ar for y in a[1:3]]
    msz = None
    for k in kib:
        try:
            v = int(str(k[2]).strip('.')[:4])
            if v >= 1906: msz = v
        except ValueError: pass
    c['tozsde'] = {'nev': (ar or kib)[0][0], 'jegyzes': [min(yrs), max(yrs)] if yrs else None, 'megszunes': msz}
    n += 1
print('független tőzsdei adat', n, 'társaságra')
# visszahívás: a tőzsde szerint az adott évben/után még élő társaságokból hányat talál a kapcsolás
res = {}
for lab, th, key in (('1917/21', 1917, '_1917'), ('1929', 1929, '_1929'), ('1936', 1936, '_1936'), ('1941', 1941, '_1941')):
    alive = [c for c in canon if c.get('tozsde') and ((c['tozsde']['jegyzes'] and c['tozsde']['jegyzes'][1] >= th) or (c['tozsde']['megszunes'] and c['tozsde']['megszunes'] >= th))]
    hit = sum(c[key] for c in alive); res[lab] = [hit, len(alive)]
    print(lab, 'tőzsde szerint él', len(alive), 'ebből a kapcsolás megtalálja', hit, f'{100*hit/len(alive):.0f}%')
# a kapcsolás szerint él, a tőzsde szerint már nem (jegyzés vége és megszűnés is a küszöb előtt)
fp = [(c['nev'], c['tozsde']) for c in canon if c.get('tozsde') and c['_1936'] and (c['tozsde']['megszunes'] and c['tozsde']['megszunes'] < 1936)]
print('ellentmondás (kapcsolás: 1936 után él, tőzsde: előbb megszűnt):', fp)
json.dump({'visszahivas': res, 'ellentmondas_1936': fp}, open('/home/claude/fs/rt232/tozsde_visszahivas_232.json','w'), ensure_ascii=False, indent=1)
json.dump(canon, open(F,'w'), ensure_ascii=False)
