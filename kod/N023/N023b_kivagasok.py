# N020c – képkivágás minden átnézendő sorhoz a forrás-PDF-ből (telefonkönyvek: oldal/hasáb/y az OCR-azonosítóból; 1933: szókeresés az oldal szövegrétegében)
import json, subprocess, os, re, unicodedata, io
from PIL import Image, ImageDraw, ImageFont
from rapidfuzz import fuzz
U = '/mnt/user-data/uploads/AI_BP_TELEFON/01_forras_pdf/'
OCC = json.load(open('elofordulasok_e.json')); FMAP = json.load(open('/home/claude/N020/oldal_fajl.json'))
NCOL = {1945: 2, 1946: 2, 1929: 3, 1936: 4, 1947: 4, 1948: 4, 1949: 4, 1950: 4, 1917: 2, 1906: 1}
DPI = 150
os.makedirs('kivagas', exist_ok=True)
_size = {}
def meret(pdf, p):
    k = (pdf, p)
    if k not in _size:
        t = subprocess.run(['pdfinfo', '-f', str(p), '-l', str(p), pdf], capture_output=True, text=True).stdout
        m = re.search(r'Page\s+\d+ size:\s+([\d.]+) x ([\d.]+)', t); _size[k] = (float(m.group(1)), float(m.group(2)))
    return _size[k]
def render(pdf, p, x, y, w, h):   # pt koordinátákban
    s = DPI / 72
    x, y, w, h = [int(v * s) for v in (x, y, w, h)]
    out = subprocess.run(['pdftoppm', '-f', str(p), '-l', str(p), '-r', str(DPI), '-x', str(max(x, 0)), '-y', str(max(y, 0)), '-W', str(w), '-H', str(h), '-gray', '-jpeg', pdf], capture_output=True).stdout
    return Image.open(io.BytesIO(out)) if out else None
def fold(s): return re.sub(r'[^a-z0-9 ]', ' ', unicodedata.normalize('NFKD', str(s).lower()).encode('ascii', 'ignore').decode())
def keres1933(pdf, p, minta, xr=None, fej=None):
    t = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), '-bbox-layout', pdf, '-'], capture_output=True, text=True).stdout
    best = None
    for ln in re.finditer(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>', t, re.S):
        words = ' '.join(re.findall(r'>([^<]+)</word>', ln.group(5)))
        if xr and not (xr[0] - 20 <= float(ln.group(1)) <= xr[1]): continue
        if fej and float(ln.group(2)) < fej: continue      # élőfej (oldal első–utolsó utcája) kihagyva
        sc = fuzz.partial_ratio(fold(minta), fold(words)) if len(fold(words).strip()) >= 3 else 0
        if best is None or sc > best[0]: best = (sc, *map(float, ln.groups()[:4]))
    return best
def kivag(o, minta):
    if o['vol'].startswith('HJ'):
        pdf = f"/home/claude/N020/pdf_forras/{o['ev']}.pdf"; lp0 = o['page']
        best = None
        for p2 in (lp0, lp0 - 1, lp0 - 2):
            if p2 < 1: continue
            b2 = keres1933(pdf, p2, minta, None, fej=0.07 * meret(pdf, p2)[1])
            if b2 and (best is None or b2[0] > best[0][0]): best = (b2, p2)
        if not best or best[0][0] < 75: return None, None
        (sc, x0, y0, x1, y1), lp = best; W, H = meret(pdf, lp)
        bd = hasabhatarok(pdf, lp, W, o['ncol'])
        ci = max(i for i in range(len(bd) - 1) if bd[i] <= x0 + 2) if any(b <= x0 + 2 for b in bd[:-1]) else 0
        c0 = min(bd[ci], x0 - 40) - 6; cw = min(max(bd[ci + 1], x1 + 120), W) + 6 - c0
        top = y0 - 34
        return render(pdf, lp, c0, top, cw, (y1 - y0) + 70), (x0 - c0 - 3, y0 - top - 3, x1 - c0 + 3, y1 - top + 3)
    f, lp = FMAP[f"{o['vol']}|{o['page']}"]; pdf = U + f
    W, H = meret(pdf, lp)
    if o['unit'] == 'szoveg':                         # 1906/1917: szövegréteg van, a tételt név szerint keressük meg
        b = keres1933(pdf, lp, o['minta'], None)
        if not b or b[0] < 75: return None, None
        _, x0, y0, x1, y1 = b
        n = NCOL[o['ev']]; bd = hasabhatarok(pdf, lp, W, n)
        ci = max([i for i in range(n) if bd[i] <= x0 + 2] or [0])
        c0, cw = bd[ci] - 6, bd[ci + 1] - bd[ci] + 12
        top = y0 - 22; h = (y1 - y0) * 1.35
        return render(pdf, lp, c0, top, cw, h + 44), (x0 - c0 - 4, 19, cw - 4, 22 + h + 2)
    if o['unit'] == 'kereses':
        b = keres1933(pdf, lp, minta)
        if not b or b[0] < 60: return None, None
        _, x0, y0, x1, y1 = b
        cw = W / 2; c0 = 0 if x0 < W / 2 else W / 2
        return render(pdf, lp, c0 + 4, y0 - 14, cw - 8, (y1 - y0) + 46), (x0 - c0 - 7, 11, x1 - c0 - 1, 14 + (y1 - y0) + 3)
    n = NCOL[o['ev']]
    if o['unit'] == 'px300': yp = o['y'] * 72 / 300
    else: yp = o['y']
    bd = hasabhatarok(pdf, lp, W, n); ci = min(max(o['col'], 1), n) - 1
    c0, cw = bd[ci], bd[ci + 1] - bd[ci]
    pad = 6
    n_sor = int(SOR.get(o.get('id', ''), 0) or 0) or (2 if o['unit'] == 'pt' else 1)
    h = min(n_sor, 5) * 9.6
    return render(pdf, lp, c0 - pad, yp - 22, cw + 2 * pad, h + 44), (pad - 2, 20, cw + pad + 2, 22 + h + 2)
import numpy as np
_gut = {}
def hasabhatarok(pdf, p, W, n):
    """a hasábközök (fehér függőleges sávok) helye pt-ben, a lap képéből: n+1 határ"""
    k = (pdf, p, n)
    if k in _gut: return _gut[k]
    out = subprocess.run(['pdftoppm', '-f', str(p), '-l', str(p), '-r', '40', '-gray', pdf], capture_output=True).stdout
    im = np.array(Image.open(io.BytesIO(out))).astype(float); h, w = im.shape
    band = im[int(h * .1):int(h * .9)]
    ink = (band < 140).mean(axis=0)
    ink = np.convolve(ink, np.ones(3) / 3, mode='same')
    xs = np.nonzero(ink > .02)[0]; L, R = (xs[0], xs[-1]) if len(xs) else (0, w - 1)
    b = [L]
    for i in range(1, n):
        exp = L + (R - L) * i / n; lo, hi = int(exp - (R - L) / n * .25), int(exp + (R - L) / n * .25)
        seg = ink[lo:hi]; b.append(lo + int(np.argmin(seg)) if len(seg) else int(exp))
    b.append(R)
    res = [x * W / w for x in b]; _gut[k] = res; return res
FONT = ImageFont.load_default()
SOR = json.load(open('sorok_szama.json'))
meta = json.load(open('kivagas_meta.json')) if os.environ.get('CSAK_HIANYZO') else {}
HJS = set(json.load(open('hj_sorok.json'))) if os.environ.get('CSAK_HJ') else None
if HJS: meta = {k: v for k, v in json.load(open('kivagas_meta.json')).items() if k not in HJS}
for rid, v in OCC.items():
    if rid in meta: continue
    tiles = []
    for o in v['elerheto']:
        try: im, mark = kivag(o, None if o['unit'] != 'kereses' else o.get('minta'))
        except Exception as e: im = None
        if im is None: continue
        im = im.convert('RGB'); s = DPI / 72
        d0 = ImageDraw.Draw(im); bx = [v * s for v in mark]
        for k in range(3): d0.rectangle([bx[0] - k, bx[1] - k, bx[2] + k, bx[3] + k], outline=(214, 30, 30))
        if im.width > 760: im = im.resize((760, int(im.height * 760 / im.width)))
        tiles.append((f"{o['ev']} · {o['page']}. old.", im))
    if not tiles: continue
    Wt = max(t[1].width for t in tiles); Ht = sum(t[1].height + 18 for t in tiles)
    can = Image.new('RGB', (Wt, Ht), (255, 255, 255)); d = ImageDraw.Draw(can); y = 0
    for lab, im in tiles:
        d.text((4, y + 3), lab, fill=(90, 90, 90), font=FONT); y += 16
        can.paste(im, (0, y)); y += im.height + 2
    can.save(f'kivagas/{rid}.jpg', quality=72, optimize=True)
    meta[rid] = [t[0] for t in tiles]
json.dump(meta, open('kivagas_meta.json', 'w'), ensure_ascii=False)
print('kivágat:', len(meta), '/', len(OCC))
