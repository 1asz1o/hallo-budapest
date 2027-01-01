# N033u – a cégidősor-lánc (194 → 194b → 194c → 194d, 208a) újrafuttatása a végleges, ellenőrzött pontokon.
# A szkriptek logikája változatlan; csak az útvonalak, és a 194b-ben a teljes betűrendes névsorok helye:
#   eddig a kötetenkénti eredeti geokódolás (05_geokodolas), most a végleges, ellenőrzött telefonkönyvi hely (N033n: V_ellenorzott,
#   az N016 rekordtáblához igazítva). Ahol a végleges helynek nincs pontja, a tétel helye ismeretlen (mint eddig a geokódolatlanoké).
# Az 1941-es cég-telefonkönyv (cegek_1941.json) helye változatlan (nem része az N033 újraszámolásnak).
import os, subprocess, shutil
K='/mnt/user-data/uploads/AI_BP_TELEFON/03_kod/'; W='/home/claude/N033/w/'
os.makedirs(W+'ceg',exist_ok=True); os.makedirs(W+'an208',exist_ok=True); os.makedirs(W+'site/img',exist_ok=True)
def masol(src,dst,csere=()):
    s=open(K+src).read()
    for a,b in csere:
        assert a in s,(src,a[:80]); s=s.replace(a,b)
    s=s.replace('/home/claude/work/',W); open(W+dst,'w').write(s)
masol('194/194_cegek_idosor.py','ceg/194_cegek_idosor.py')
masol('194/194b_kapcsolas_teljes.py','ceg/194b_kapcsolas_teljes.py',[
 ("O = '/mnt/user-data/outputs/AI_BP_TELEFON/05_geokodolas/'","O = '/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/'"),
 ("""    for r in csv.DictReader(open(f, encoding='utf-8-sig'), delimiter=';'):
        n = (r.get(kn) or '').strip()
        if not n: continue
        try: la, lo = float(r[kla]), float(r[klo])
        except: la = lo = None
        out.append(dict(w=szavak(n), d=dig(r.get(ks)), lat=la, lon=lo))""",
  """    for ri, r in enumerate(csv.DictReader(open(f, encoding='utf-8-sig'), delimiter=';')):
        n = (r.get(kn) or '').strip()
        if not n: continue
        la, lo = _POS.get((ev, str(ri) if ev in (1906, 1917) else r.get('id')), (None, None))   # N033: végleges, ellenőrzött hely
        out.append(dict(w=szavak(n), d=dig(r.get(ks)), lat=la, lon=lo))"""),
 ("def szavak(n):","""import pandas as _pd
_A = _pd.read_pickle('/home/claude/N016/out_a.pkl'); _V = _pd.read_pickle('/home/claude/N033/V_ellenorzott.pkl')
_POS = {(int(e), str(i)): (float(la), float(lo)) for e, i, la, lo in zip(_A.ev, _A.id, _V.lat, _V.lon) if la == la}
def szavak(n):""")])
masol('194/194c_racs.py','ceg/194c_racs.py')
masol('194/194d_abrak.py','ceg/194d_abrak.py')
masol('208/208a_ceg_parok.py','ceg/208a_ceg_parok.py')
for f in ['ceg/194_cegek_idosor.py','ceg/194b_kapcsolas_teljes.py','ceg/194c_racs.py','ceg/194d_abrak.py','ceg/208a_ceg_parok.py']:
    r=subprocess.run(['python3',W+f],capture_output=True,text=True,cwd=W+'ceg')
    print('==',f,r.returncode); print(r.stdout[-1500:] if r.returncode==0 else r.stderr[-2500:])
