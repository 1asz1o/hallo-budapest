# 250d – a cégidősor-lánc (194 → 194b → 194c → 194d → 208a → N033aa) újrafuttatása egy adott adatkönyvtáron.
# A szkriptek logikája változatlan (N033u szerint); csak az útvonalak változnak.
# Eltérés az N033u-tól: a 194b teljes névsorainak koordinátája a kötetenkénti geokódolás (05_geokodolas), mert az N016/N033
#   ellenőrzött hely-táblái (pickle) nem maradtak meg. A honlap rétegei és a 194d ábrái csak azt használják, hogy egy cég
#   megvan-e a másik év teljes névsorában (név, ill. hívószám alapján); a koordináta csak a helyben maradt / elköltözött
#   címkét befolyásolja, amelyet egyik kimenet sem használ.
# Használat: python3 250d_ceg_lanc.py <munkagyökér> [lépések vesszővel]   (a gyökérben site/data a bemenő adat; kimenet: site/data/racs, site/img, ceg/, an208/)
import os, subprocess, sys
K = '/mnt/user-data/uploads/AI_BP_TELEFON/03_kod/'
W = sys.argv[1].rstrip('/') + '/'
for d in ('ceg', 'an208', 'site/img', 'site/data/racs'): os.makedirs(W + d, exist_ok=True)
def masol(src, dst, csere=(), altalanos=True):
    s = open(K + src).read()
    for a, b in csere:
        assert a in s, (src, a[:80]); s = s.replace(a, b)
    if altalanos: s = s.replace('/home/claude/work/', W)   # az N033aa a 194-es forrásban maga cseréli a régi útvonalat
    open(W + dst, 'w').write(s)
masol('194/194_cegek_idosor.py', 'ceg/194_cegek_idosor.py')
masol('194/194b_kapcsolas_teljes.py', 'ceg/194b_kapcsolas_teljes.py',
      [("O = '/mnt/user-data/outputs/AI_BP_TELEFON/05_geokodolas/'", "O = '/mnt/user-data/uploads/AI_BP_TELEFON/05_geokodolas/'")])
masol('194/194c_racs.py', 'ceg/194c_racs.py')
masol('194/194d_abrak.py', 'ceg/194d_abrak.py')
masol('208/208a_ceg_parok.py', 'ceg/208a_ceg_parok.py')
masol('N033/N033aa_ceg_utca.py', 'ceg/N033aa_ceg_utca.py',
      [("UJ='/home/claude/N033/w/site/data/'; M='/mnt/user-data/uploads/AI_BP_TELEFON/08_honlap/hallo-budapest/data/'; KI='/home/claude/N033/w/site/data/racs/'",
        f"UJ='{W}site/data/'; M='{W}site/data/'; KI='{W}site/data/racs/'"),
       ("open('/home/claude/N033/N033_ceg_utca_stat.json','w')", f"open('{W}ceg/N033aa_ceg_utca_stat.json','w')")], altalanos=False)
LEPESEK = sys.argv[2].split(',') if len(sys.argv) > 2 else ['194_cegek_idosor.py', '194b_kapcsolas_teljes.py', '194c_racs.py', '194d_abrak.py', '208a_ceg_parok.py', 'N033aa_ceg_utca.py']
for f in LEPESEK:
    r = subprocess.run([sys.executable, W + 'ceg/' + f], capture_output=True, text=True, cwd=W + 'ceg')
    print('==', f, r.returncode); print(r.stdout[-1800:] if r.returncode == 0 else r.stderr[-3000:])
    if r.returncode: sys.exit(1)
