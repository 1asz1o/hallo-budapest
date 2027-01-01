
import pypdfium2 as pdfium, os, glob, pandas as pd, numpy as np
from PIL import Image
R=r'C:\Users\ffuk\Downloads\AI_BP_TELEFON'
DIRS={'1906':'1906-11_beturendes','1917':'1917_betu-es-szaknevsor','1929':'1929-05_betu-es-szaknevsor','1936':'1936-05_beturendes','1947':'1947-01_beturendes','1948':'1948-03_beturendes','1949':'1949-12_beturendes','1950':'1950-12_beturendes'}
PDFS={v:[(int(os.path.basename(f).rsplit('_p',1)[1][:-4].split('-')[0]),int(os.path.basename(f).rsplit('_p',1)[1][:-4].split('-')[1]),f) for f in sorted(glob.glob(os.path.join(R,'01_forras_pdf',d,'*.pdf')))] for v,d in DIRS.items()}
_docs={}
def page_img(vol,page):
    for a,b,f in PDFS[vol]:
        if a<=page<=b:
            doc=_docs.get(f) or _docs.setdefault(f,pdfium.PdfDocument(f)); pg=doc[page-a]
            w,h=pg.get_size()
            imgs=[o for o in pg.get_objects() if o.type==pdfium.raw.FPDF_PAGEOBJ_IMAGE]
            iw,ih=max((o.get_px_size() for o in imgs),key=lambda s:s[0]*s[1]) if imgs else (w*300/72,h*300/72)
            im=pg.render(scale=ih/h).to_pil().convert('L')
            return im,h,ih
    raise KeyError((vol,page))
LH={'1906':0.0105,'1917':0.0085,'1929':0.0085,'1936':0.0075,'1947':0.0075,'1948':0.0075,'1949':0.0075,'1950':0.0075}
def crop_box(r,W,H,hpt,ih):
    yf = r.y/hpt if r.scale==0 else r.y/(r.scale*ih)
    lh=LH[r.vol]*H
    top=int(max(0,yf*H-2.0*lh)); bot=int(min(H,yf*H+(max(r.sorok,2)+2.5)*lh))
    cw=W/r.ncol; x0=int(max(0,(r.col-1)*cw-0.06*cw)); x1=int(min(W,r.col*cw+0.06*cw))
    return x0,top,x1,bot
