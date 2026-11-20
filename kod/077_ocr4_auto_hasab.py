import cv2,numpy as np,subprocess,os,sys,glob,json,csv,io,concurrent.futures as cf
os.environ['TESSDATA_PREFIX']='/home/claude/work/tessdata'
PAD=int(os.environ.get("OCR_PAD","22"))
def columns_auto(gray):
    h,w=gray.shape
    th=cv2.threshold(gray,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)[1]
    vl=cv2.morphologyEx(th,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(1,h//6)))      # függőleges hasábelválasztó vonalak
    vl=cv2.dilate(vl,cv2.getStructuringElement(cv2.MORPH_RECT,(7,1)))
    VLX=np.where(vl[int(h*.1):int(h*.95)].sum(0)>0.3*255*h*.85)[0]
    bw=(th>0)&~(vl>0)
    body=bw[int(h*.10):int(h*.95)]
    prof=np.convolve(body.sum(0).astype(float),np.ones(5)/5,'same')
    low=prof<max(3.0,prof.max()*.03)
    low[VLX]=True
    # vékony (≤16 px) tintás sáv két üres sáv között = hasábelválasztó vonal -> üresnek tekintjük
    x=0
    while x<w:
        if not low[x]:
            y=x
            while y<w and not low[y]: y+=1
            if y-x<=16 and x>0 and y<w and low[max(0,x-2):x].all() and low[y:y+2].all(): low[x:y]=True
            x=y
        else: x+=1
    gaps=[];x=0
    while x<w:
        if low[x]:
            y=x
            while y<w and low[y]: y+=1
            if y-x>=12: gaps.append((x,y))
            x=y
        else: x+=1
    edges=[0]+[ (a+b)//2 for a,b in gaps]+[w]
    segs=[(edges[i],edges[i+1]) for i in range(len(edges)-1)]
    segs=[(a,b) for a,b in segs if prof[a:b].sum()>0.02*prof.sum()]
    wide=[(a,b) for a,b in segs if b-a>0.18*w]          # keskeny hirdetéscsík / lapszél kiejtve
    if len(wide)>=4 or not wide: return wide
    L,R=wide[0][0],wide[-1][1]; n=4 if (R-L)>0.7*w else len(wide)       # tartalék: 4 hasáb a hirdetéscsík nélküli sávban, völgykereséssel
    sm=np.convolve(prof,np.ones(15)/15,'same'); cuts=[L]
    for k in range(1,n):
        c=int(L+(R-L)*k/n); a,b=int(c-(R-L)*.06),int(c+(R-L)*.06); cuts.append(a+int(np.argmin(sm[a:b])))
    cuts.append(R)
    return [(cuts[i],cuts[i+1]) for i in range(n)]
def columns(gray,ncol):
    h,w=gray.shape
    bw=(cv2.threshold(gray,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)[1]>0)
    body=bw[int(h*.12):int(h*.95)]
    prof=np.convolve(body.sum(0).astype(float),np.ones(5)/5,'same')
    xs=np.where(prof>prof.max()*.05)[0]; L,R=xs[0],xs[-1]
    cuts=[max(0,L-10)]
    for k in range(1,ncol):
        c=L+(R-L)*k/ncol; a,b=int(c-(R-L)*.05),int(c+(R-L)*.05)
        k2=12; best=(-1,int(c))
        for x in range(a,b):                    # hasáb bal széle: a tintaprofil legmeredekebb felfutása
            rise=prof[x+1:x+1+k2].mean()-prof[x-k2:x].mean()-prof[x-k2:x].mean()
            if rise>best[0]: best=(rise,x)
        x=best[1]; ref=prof[x+1:x+1+k2].mean(); n=0
        while n<45 and prof[x]>0.08*ref: x-=1; n+=1   # vissza a hasábköz tintamentes sávjáig
        best=(best[0],x-3)
        cuts.append(best[1])
    cuts.append(min(w,R+10))
    return cuts
def deskew(im):
    small=cv2.resize(im,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
    bw=(cv2.threshold(small,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)[1]>0).astype(np.float32)
    h,w=bw.shape; best=(0,0.0)
    for ang in np.arange(-1.5,1.51,0.1):
        M=cv2.getRotationMatrix2D((w/2,h/2),ang,1); r=cv2.warpAffine(bw,M,(w,h))
        v=float(np.var(r.sum(0)))            # függőleges vetület: a hasábközök élessége
        if v>best[0]: best=(v,ang)
    ang=best[1]
    if abs(ang)<0.05: return im,0.0
    H,W=im.shape; M=cv2.getRotationMatrix2D((W/2,H/2),ang,1)
    return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderValue=255),float(ang)
def run(args):
    try: return _run(args)
    except Exception as e:
        pdf,page,ncol,scale,out=args
        json.dump(dict(page=page,error=repr(e)[:300],cols=[]),open(f"{out}/p{page:04d}.json",'w'))
        return page
def _run(args):
    pdf,page,ncol,scale,out=args
    tmp=f"/tmp/ocr_{os.getpid()}_{page}"
    subprocess.run(['pdfimages','-f',str(page),'-l',str(page),'-png',pdf,tmp],check=True)
    im=None
    for f in sorted(glob.glob(tmp+'-*.png'),key=os.path.getsize,reverse=True):     # a legnagyobb beágyazott kép az oldalkép
        im=cv2.imread(f,cv2.IMREAD_GRAYSCALE)
        if im is not None and min(im.shape)>400: break
        im=None
    if im is None:                                                                  # tartalék: az oldal kirajzolása 300 dpi-n
        subprocess.run(['pdftoppm','-f',str(page),'-l',str(page),'-r','300','-gray','-png','-singlefile',pdf,tmp+'_r'],check=True)
        im=cv2.imread(tmp+'_r.png',cv2.IMREAD_GRAYSCALE)
    if scale!=1: im=cv2.resize(im,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
    im,ang=deskew(im)
    if ncol==0:
        segs=columns_auto(im)
    else:
        c=columns(im,ncol); segs=[(c[i],c[i+1]) for i in range(ncol)]
    res=[]
    for i,(x0,x1) in enumerate(segs):
        p=f"{tmp}_c{i}.png"; cv2.imwrite(p,im[:,max(0,x0-6):min(im.shape[1],x1+PAD)])
        t=subprocess.run(['tesseract',p,'-','-l','hun','--psm','6','-c','tessedit_create_tsv=1'],capture_output=True,text=True).stdout
        lines={}
        for r in csv.DictReader(io.StringIO(t),delimiter='\t',quoting=csv.QUOTE_NONE):
            if r['level']!='5' or not r['text'].strip(): continue
            k=(int(r['block_num']),int(r['par_num']),int(r['line_num']))
            d=lines.setdefault(k,dict(words=[],wl=[],l=10**9,t=10**9,b=0,r=0,conf=[]))
            l,tp,wd,ht=int(r['left']),int(r['top']),int(r['width']),int(r['height'])
            d['words'].append(r['text']); d['wl'].append(l); d['l']=min(d['l'],l); d['t']=min(d['t'],tp); d['b']=max(d['b'],tp+ht); d['r']=max(d['r'],l+wd); d['conf'].append(float(r['conf']))
        L=[dict(text=' '.join(d['words']),wl=d['wl'],l=d['l'],t=d['t'],b=d['b'],r=d['r'],conf=round(sum(d['conf'])/len(d['conf']),1)) for d in lines.values()]
        L.sort(key=lambda d:d['t'])
        res.append(dict(col=i+1,x0=int(x0),x1=int(x1),lines=L))
    for f in glob.glob(tmp+'*'): os.remove(f)
    json.dump(dict(page=page,scale=scale,skew=round(ang,2),h=int(im.shape[0]),w=int(im.shape[1]),cols=res),open(f"{out}/p{page:04d}.json",'w'),ensure_ascii=False)
    return page
if __name__=='__main__':
    pdf,a,b,ncol,scale,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]),sys.argv[6]
    os.makedirs(out,exist_ok=True)
    with cf.ProcessPoolExecutor(4) as ex: list(ex.map(run,[(pdf,p,ncol,scale,out) for p in range(a,b+1)]))
    print('done',out)
