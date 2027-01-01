# H006 segéd – a 174c összesítői a pálya-CSV-ből (a 174c_valtas_1931_1933.py S-blokkjának megismétlése)
import csv, collections, json
def stat(path):
    ki = list(csv.DictReader(open(path, encoding='utf-8'), delimiter=';'))
    Bo = lambda v: v == 'True'
    for x in ki: x['b'] = Bo(x['biztos']); x['v'] = Bo(x['valt_31_33']); x['v42'] = None if x['valt_33_42'] == '' else Bo(x['valt_33_42'])
    st = collections.Counter((x['b'], x['v']) for x in ki)
    pct = lambda a, b: round(100 * a / max(1, a + b), 1)
    S = dict(biztos=[st[(True, True)], st[(True, False)], pct(st[(True, True)], st[(True, False)])],
             bizonytalan=[st[(False, True)], st[(False, False)], pct(st[(False, True)], st[(False, False)])])
    B = [x for x in ki if x['b']]
    S['keruletenkent_31_33'] = {k: [len(L), round(100 * sum(x['v'] for x in L) / max(1, len(L)), 1)] for k in ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X'] for L in [[x for x in B if x['kerulet'] == k]]}
    S['tipusvaltas_31_33'] = dict(collections.Counter(f"{x['tip31']}→{x['tip33']}" for x in B if x['tip31'] != x['tip33']))
    P = [x for x in B if x['v42'] is not None]
    S['palya_n'] = len(P)
    S['palya'] = dict(collections.Counter(('V' if x['v'] else '-') + ('V' if x['v42'] else '-') for x in P))
    v3133 = sum(x['v'] for x in P) / len(P); v3342 = sum(x['v42'] for x in P) / len(P)
    D = [x for x in P if x['idozites_38'] in ('1938_elott', '1938_utan')]
    u = sum(x['idozites_38'] == '1938_utan' for x in D) / max(1, len(D))
    S['szakasz_arany'] = {'1931–1933': round(100 * v3133, 1), '1933–1937': round(100 * v3342 * (1 - u), 1), '1937–1942': round(100 * v3342 * u, 1)}
    return S
if __name__ == '__main__':
    import sys; print(json.dumps(stat(sys.argv[1]), ensure_ascii=False))
