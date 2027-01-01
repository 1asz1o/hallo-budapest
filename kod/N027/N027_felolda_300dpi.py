# N023c – a keret oda kerül, ahol az utcanév ténylegesen áll: az oldal hasábjából a becsült hely körüli sávot OCR-rel elolvassuk
# (tesseract), és a forrásbeli utcanév-alakhoz (+ házszám) leginkább hasonló sort keretezzük be.
import json, re, unicodedata, io, subprocess, os, sys
import pytesseract
from PIL import Image, ImageDraw
from rapidfuzz import fuzz
exec(open('N023b_kivagasok.py').read().split('import numpy as np')[0].replace("SOR = json.load(open('sorok_szama.json'))", ''), globals())
exec('import numpy as np\n' + open('N023b_kivagasok.py').read().split('import numpy as np', 1)[1].split('SOR = ')[0], globals())
R = {r['id']: r for r in json.load(open('elteres_sorok_BELSO.json'))}
def nrm(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', str(s).lower()).encode('ascii', 'ignore').decode())
def celszoveg(r):
    a = re.sub(r'(?i)[-\s]*(utcz?a|ucca|u\.?|ut|út|tér|ter|körút|krt\.?)$', '', r['a'].strip())
    return nrm(a), (str(r['h']) if r['h'] is not None else '')
DPI = 300
def ocr_sorok(pdf, lp, x, y, w, h):
    im = render(pdf, lp, x, y, w, h)          # render: pt koordináták → kép (a modul DPI-jével)
    sc = im.width / w
    d = pytesseract.image_to_data(im, lang='deu', config='--psm 6', output_type=pytesseract.Output.DICT)
    L = {}
    for i, t in enumerate(d['text']):
        if not t.strip(): continue
        k = (d['block_num'][i], d['par_num'][i], d['line_num'][i])
        e = L.setdefault(k, dict(t=[], y0=1e9, y1=0))
        e['t'].append(t); e['y0'] = min(e['y0'], d['top'][i]); e['y1'] = max(e['y1'], d['top'][i] + d['height'][i])
    return [(' '.join(e['t']), y + e['y0'] / sc, y + e['y1'] / sc) for e in L.values()]
meta = {}; jo = 0
for rid, v in json.load(open('elofordulasok_e.json')).items():
    if not v['elerheto']: continue
    if os.path.exists(f'oldal2/{rid}.jpg'): continue
    o = v['elerheto'][0]; r = R[rid]
    f, lp = FMAP[f"{o['vol']}|{o['page']}"]; pdf = U + f; W, H = meret(pdf, lp)
    n = NCOL[o['ev']]; bd = hasabhatarok(pdf, lp, W, n)
    if o['unit'] == 'szoveg':
        b = keres1933(pdf, lp, o['minta'], None)
        if not b: continue
        _, x0, y0, x1, y1 = b; yc = y0
        ci = max([i for i in range(n) if bd[i] <= x0 + 2] or [0])
    else:
        yc = o['y'] * 72 / 300; ci = min(max(o['col'], 1), n) - 1
    c0, cw = bd[ci] - 4, bd[ci + 1] - bd[ci] + 8
    tl = None
    if o['unit'] == 'szoveg':                     # 1906/1917: a szövegrétegben keressük az utcát a név közelében
        b2 = keres1933(pdf, lp, f"{r['a']} {r['h'] or ''}".strip(), None)
        if b2 and b2[0] >= 75 and abs(b2[2] - yc) < 80: tl = b2
    ab = max(0, yc - 120); fb = min(H, yc + 160)
    sor = ocr_sorok(pdf, lp, c0, ab, cw, fb - ab)
    cel, hsz = celszoveg(r)
    best = None
    for t, s0, s1 in sor:
        nt = nrm(t); sc = fuzz.partial_ratio(cel, nt) if len(cel) >= 3 else 0
        if hsz and hsz in re.findall(r'\d+', t): sc += 8
        if re.search(r'(?i)(-u\b|-u\.|u\.\s*\d|utc|ucc|-ut\b|-út|tér|t[eé]r\b|krt|körút|köz\b|sor\b|rakpart)', t): sc += 6
        sc -= abs(s0 - yc) / 80          # a becsült helyhez közelebbi sort részesítjük előnyben
        if best is None or sc > best[0]: best = (sc, t, s0, s1)
    if tl:
        best = (tl[0], 'szövegréteg', tl[2] - 1, tl[4] + 1); c0 = max(0, tl[1] - 200); cw = min(W, tl[3] + 30) - c0
    if best and best[0] >= 70 and len(nrm(best[1])) >= 6:
        _, t, s0, s1 = best; jo += 1; pontos = True
        if hsz and hsz not in re.findall(r'\d+', t):      # a házszám a következő sorban lehet: azt is bekeretezzük
            kov = sorted([x for x in sor if x[1] > s0 + 2], key=lambda x: x[1])
            if kov and kov[0][1] - s1 < 12 and hsz in re.findall(r'\d+', kov[0][0]): s1 = kov[0][2]
    else:
        s0, s1 = yc, yc + 10; pontos = False
    top = s0 - 30; hh = (s1 - s0) + 60
    im = Image.new('RGB',(10,10))
    sc = im.width / (cw + 8); dr = ImageDraw.Draw(im)
    dr.rectangle([(50 * sc) if tl else 2, (s0 - top - 3) * sc, im.width - 3, (s1 - top + 3) * sc], outline=(220, 0, 0) if pontos else (230, 140, 0), width=3)
    pass
    # N027: fél oldal, 300 dpi, teljes szélesség, a keresett sor köré (olvasható méret)
    try:
        sD = 300 / 72
        oi = subprocess.run(['pdftoppm', '-f', str(lp), '-l', str(lp), '-r', '300', '-gray', '-jpeg', '-jpegopt', 'quality=90', pdf], capture_output=True).stdout
        op = Image.open(io.BytesIO(oi)).convert('L'); PW, PH = op.size
        bx0 = (tl[1] - 10) if tl else (c0 - 4)
        fel = H / 2; y_a = max(0, min(H - fel, (s0 + s1) / 2 - fel / 2))
        op = op.crop((0, int(y_a * sD), PW, int((y_a + fel) * sD))).convert('RGB'); od = ImageDraw.Draw(op)
        od.rectangle([bx0 * sD, (s0 - 3 - y_a) * sD, (c0 + cw + 4) * sD, (s1 + 3 - y_a) * sD], outline=(220, 0, 0) if pontos else (230, 140, 0), width=5)
        os.makedirs('oldal2', exist_ok=True); op.save(f'oldal2/{rid}.jpg', quality=62, optimize=True)
        yfr = round((s0 - y_a) / fel, 4); xfr = round(max(0, bx0) / W, 4)
    except Exception as e:
        print(rid, e); yfr = xfr = None
    meta[rid] = dict(yfr=yfr, xfr=xfr, pontos=pontos, ocr=best[1] if best else '', pont=round(best[0], 1) if best else None, lap=f"{o['ev']} · {o['page']}. old.")
    open('n027_meta.jsonl','a').write(json.dumps(dict(id=rid,**meta[rid]),ensure_ascii=False)+'\n')
json.dump(meta, open('kivagas_meta_n027.json', 'w'), ensure_ascii=False, indent=0)
print('kártya', len(meta), 'utcanév megtalálva', jo)
