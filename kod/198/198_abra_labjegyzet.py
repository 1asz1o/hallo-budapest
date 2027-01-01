# 198 – a régebbi ábrák lábjegyzetéből a belső munkaszámok (048., (037), „038-as jelentés” stb.) kivágása pixelszinten:
# a lábjegyzetsor szóhatárait OCR-rel keressük meg, a hivatkozást kivágjuk, a sor maradékát balra toljuk.
import re, sys, pytesseract
from PIL import Image
SRC = '/home/claude/work/site/img/'; OUT = '/home/claude/work/kiadas/img/'
NUM = re.compile(r'^(?:\(0\d\d\)|0\d\d)[.,]?$')
def sorok(im, y0):
    s = im.crop((0, y0, im.width, im.height)); big = s.resize((s.width * 3, s.height * 3))
    d = pytesseract.image_to_data(big, lang='hun', config='--psm 6', output_type=pytesseract.Output.DICT)
    W = []
    for i, t in enumerate(d['text']):
        if t.strip(): W.append(dict(t=t, x0=d['left'][i] // 3, x1=(d['left'][i] + d['width'][i]) // 3, y0=y0 + d['top'][i] // 3, y1=y0 + (d['top'][i] + d['height'][i]) // 3, ln=(d['block_num'][i], d['par_num'][i], d['line_num'][i])))
    return W
def kivag(im, x0, x1, ya, yb):  # [x0,x1) oszlopok törlése a sorban, a maradék balra tolva
    row = im.crop((x1, ya, im.width, yb)); im.paste((255, 255, 255), (x0, ya, im.width, yb)); im.paste(row, (x0, ya))
def fajl(nev, frac=0.07):
    im = Image.open(SRC + nev).convert('RGB'); y0 = int(im.height * (1 - frac)); W = sorok(im, y0); n = 0
    lines = {}
    for w in W: lines.setdefault(w['ln'], []).append(w)
    for L in lines.values():
        ya = min(w['y0'] for w in L) - 2; yb = max(w['y1'] for w in L) + 3
        for i in range(len(L) - 1, -1, -1):
            w = L[i]
            if w['t'].startswith('038-as') and i + 3 < len(L) + 1:  # „A csoportnevek a 038-as jelentés táblázata szerint.” → a mondat törlése
                j = i
                while j > 0 and not L[j - 1]['t'].endswith('.'): j -= 1
                im.paste((255, 255, 255), (L[j]['x0'] - 2, ya, im.width, yb)); n += 1; break
            if NUM.match(w['t']) and i > 0:
                p = L[i - 1]; dot = 4
                if w['t'].endswith('.') and p['t'][-1] in ',;':      # „feldolgozás, 048.” → „feldolgozás.”
                    kivag(im, p['x1'] - dot, w['x1'] - dot, ya, yb)
                elif w['t'].endswith('.'):                          # „1933. 051.” → „1933.”
                    kivag(im, p['x1'], w['x1'], ya, yb)
                elif w['t'].endswith(','):                          # „szaknévsor (037),” → „szaknévsor,”
                    kivag(im, p['x1'], w['x1'] - dot, ya, yb)
                else:                                               # „címpontjai (035) és”
                    kivag(im, p['x1'], w['x1'], ya, yb)
                n += 1
    im.save(OUT + nev); return n, ' '.join(w['t'] for w in W)
if __name__ == '__main__':
    for f in sys.argv[1:]:
        n, t = fajl(f); print(f, n, '|', t[-160:])
