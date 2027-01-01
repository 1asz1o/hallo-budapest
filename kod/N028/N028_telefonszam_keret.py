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

import sys as _s
PART=int(_s.argv[1]); NP=int(_s.argv[2])
S={r['id']:r for r in json.load(open('app/sorok.json'))}
def dig(t): return re.sub(r'\D','',t)
def tokens(img):
    d = pytesseract.image_to_data(img, lang='deu', config='--psm 11', output_type=pytesseract.Output.DICT)
    T=[(d['text'][i],d['left'][i],d['top'][i],d['width'][i],d['height'][i]) for i in range(len(d['text'])) if d['text'][i].strip()]
    return T
OLD=json.load(open('kivagas_meta_ocr.json'))
KESZ={json.loads(l)['id'] for l in open('n028v3.jsonl') if json.loads(l)['talalt']}
def ham(a,b): return sum(x!=y for x,y in zip(a,b)) if len(a)==len(b) else 9
def keres(T, tel, xe, ye):
    tg=dig(tel); C=[]
    if len(tg)<3: return []
    for i,(t,x,y,w,h) in enumerate(T):
        dt=dig(t)
        if dt.startswith('0') and len(dt)>len(tg): dt=dt[1:]
        cands=[(dt,(x,y,w,h))]
        if i+1<len(T):
            t2,x2,y2,w2,h2=T[i+1]
            if abs(y2-y)<h and x2-(x+w)<3*h: cands.append((dt+dig(t2),(x,y,x2+w2-x,max(h,h2))))
        for d,bb in cands:
            if not d: continue
            hm = ham(d,tg)
            if hm==9 and len(d)==len(tg)-1 and tg.endswith(d) and len(d)>=4: hm=0
            if hm==9 and len(d)==len(tg)+1 and d.endswith(tg): hm=0
            if hm==0 or (hm==1 and len(tg)>=5):
                dist=abs(bb[1]-ye)+0.3*abs(bb[0]-xe)
                C.append((hm*100000+dist,bb))
    C.sort(key=lambda c:c[0])
    return [c[1] for c in C]
os.makedirs('oldal4',exist_ok=True)
items=[(rid,v) for rid,v in json.load(open('elofordulasok_e.json')).items() if v['elerheto']]
for k,(rid,v) in enumerate(items):
    if k%NP!=PART: continue
    r=S.get(rid)
    if not r or not r.get('kik') or not r['kik'][0].get('tel') or rid in KESZ: continue
    tel=r['kik'][0]['tel']; o=v['elerheto'][0]
    try:
        f, lp = FMAP[f"{o['vol']}|{o['page']}"]; pdf = U + f; W, H = meret(pdf, lp)
        n = NCOL[o['ev']]; bd = hasabhatarok(pdf, lp, W, n)
        oi = subprocess.run(['pdftoppm','-f',str(lp),'-l',str(lp),'-r','300','-gray','-jpeg','-jpegopt','quality=90',pdf],capture_output=True).stdout
        pg = Image.open(io.BytesIO(oi)).convert('L'); PW,PH=pg.size; sD=PW/W
        om=OLD.get(rid,{}); ye=(om.get('yfr') if om.get('yfr') is not None else 0.5)*PH; xe=(om.get('xfr') or 0)*PW
        hits=keres(tokens(pg), tel, xe, ye)
        if not hits:
            open('n028v4.jsonl','a').write(json.dumps(dict(id=rid,talalt=0,n=0))+'\n'); continue
        yest=(r.get('yfr') or 0.5)
        # régi becsült hely: a fél oldal tetejéhez mért; teljes oldalon kb.
        x,y,w,h=hits[0]
        xpt=(x+w/2)/sD; ci=max([i for i in range(n) if bd[i]<=xpt] or [0]); ci=min(ci,n-1)
        c0=bd[ci]-3; c1=bd[ci+1]+3 if ci+1<len(bd) else W
        bal = (x - bd[ci]*sD) < (c1-c0)*sD*0.25
        if bal: y0=y-6; y1=y+3.3*h
        else: y0=y-2.6*h; y1=y+h+6
        fel=PH/2; ya=max(0,min(PH-fel,(y0+y1)/2-fel/2))
        im=pg.crop((0,int(ya),PW,int(ya+fel))).convert('RGB'); dr=ImageDraw.Draw(im)
        dr.rectangle([c0*sD,y0-ya,c1*sD,y1-ya],outline=(220,0,0),width=5)
        dr.rectangle([x-8,y-ya-6,x+w+8,y+h-ya+6],outline=(0,90,220),width=6)
        if im.width>1600: im=im.resize((1600,int(im.height*1600/im.width)))
        im.save(f'oldal4/{rid}.jpg',quality=62,optimize=True)
        open('n028v4.jsonl','a').write(json.dumps(dict(id=rid,talalt=1,n=len(hits),hit=[int(q) for q in hits[0]],bal=bool(bal),yfr=round((y0-ya)/fel,4),xfr=round(c0/W,4)))+'\n')
    except Exception as e:
        open('n028v4.jsonl','a').write(json.dumps(dict(id=rid,talalt=0,hiba=str(e)[:100]))+'\n')
