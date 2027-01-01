import json, re, difflib, sys
old = json.load(open('/home/claude/fs/rt/rt_1906_1909.json'))
def norm(s):
    s = (s or '').lower()
    s = re.sub(r'r\.?\s*-?\s*t\.?', ' ', s)
    s = re.sub(r'[^a-záéíóöőúüű0-9 ]', ' ', s)
    return ' '.join(s.split())
def num(x):
    try: return int(x)
    except: return None
out = {}
for ev in ['1906','1907','1908','1909']:
    K = json.load(open(f'/home/claude/fs/rt/kezi/kezi_{ev}.json'))
    O = list(old[ev].values())
    on = [norm(o.get('nev')) for o in O]
    used = set(); st = dict(kezi=len(K), regi=len(O), parositott=0, hianyzik_regibol=0,
        nev_elter=0, ev_elter=0, toke_elter=0, merleg_elter=0, folyo_elter=0, athozat_elter=0)
    hibak = []
    for k in K:
        kn = norm(k['nev'])
        m = difflib.get_close_matches(kn, on, n=3, cutoff=0.75)
        j = None
        for c in m:
            for i, x in enumerate(on):
                if x == c and i not in used: j = i; break
            if j is not None: break
        if j is None:
            st['hianyzik_regibol'] += 1; hibak.append((k['no'], k['nev'], 'hiányzik a régi kinyerésből')); continue
        used.add(j); o = O[j]; st['parositott'] += 1
        if norm(o.get('nev')) != kn: st['nev_elter'] += 1
        if o.get('alapitas') != num(k.get('alapitas')): st['ev_elter'] += 1; hibak.append((k['no'], k['nev'], f"alapítás régi {o.get('alapitas')} ≠ {k.get('alapitas')}"))
        if o.get('toke') != num(k.get('toke')): st['toke_elter'] += 1; hibak.append((k['no'], k['nev'], f"tőke régi {o.get('toke')} ≠ {k.get('toke')}"))
        for f, g in [('merleg_szerint','merleg'),('folyo_nyereseg','folyo'),('athozat','athozat')]:
            ov = o.get(f); kv = num(k.get(g)) or 0
            if (ov or 0) != kv:
                st[{'merleg':'merleg_elter','folyo':'folyo_elter','athozat':'athozat_elter'}[g]] += 1
                hibak.append((k['no'], k['nev'], f"{g} régi {ov} ≠ {kv}"))
    st['regi_hulladek_sor'] = len(O) - len(used)
    out[ev] = dict(stat=st, hibak=hibak)
    print(ev, st)
json.dump(out, open('/home/claude/fs/rt/kezi/osszevetes_regi_kezi.json','w'), ensure_ascii=False, indent=1)
