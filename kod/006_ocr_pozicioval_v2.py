import cv2,numpy as np,subprocess,os,sys,glob,json,csv,io,concurrent.futures as cf
os.environ['TESSDATA_PREFIX']='/home/claude/work/tessdata'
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
    cuts=columns(im,ncol); res=[]
    for i in range(ncol):
        x0,x1=cuts[i],cuts[i+1]; p=f"{tmp}_c{i}.png"; cv2.imwrite(p,im[:,x0:x1])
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
