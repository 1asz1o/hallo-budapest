import cv2,numpy as np,subprocess,os,sys,glob,concurrent.futures as cf
os.environ['TESSDATA_PREFIX']='/home/claude/work/tessdata'
def columns(gray,ncol):
    h,w=gray.shape
    bw=(cv2.threshold(gray,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)[1]>0)
    body=bw[int(h*.12):int(h*.95)]
    prof=np.convolve(body.sum(0).astype(float),np.ones(9)/9,'same')
    xs=np.where(prof>prof.max()*.05)[0]; L,R=xs[0],xs[-1]
    cuts=[L]
    for k in range(1,ncol):
        c=L+(R-L)*k/ncol; a,b=int(c-(R-L)*.05),int(c+(R-L)*.05)
        cuts.append(a+int(np.argmin(prof[a:b])))
    cuts.append(R)
    return cuts
def run(args):
    pdf,page,ncol,scale,out=args
    tmp=f"/tmp/ocr_{os.getpid()}_{page}"
    subprocess.run(['pdfimages','-f',str(page),'-l',str(page),'-png',pdf,tmp],check=True)
    im=cv2.imread(sorted(glob.glob(tmp+'-*.png'))[0],cv2.IMREAD_GRAYSCALE)
    if scale!=1: im=cv2.resize(im,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
    cuts=columns(im,ncol); txt=[]
    for i in range(ncol):
        col=im[:,max(0,cuts[i]-8):cuts[i+1]+8] if i<ncol-1 else im[:,max(0,cuts[i]-8):]
        p=f"{tmp}_c{i}.png"; cv2.imwrite(p,col)
        t=subprocess.run(['tesseract',p,'-','-l','hun','--psm','6'],capture_output=True,text=True).stdout
        txt.append(f"##COL {i+1}\n"+t)
    for f in glob.glob(tmp+'*'): os.remove(f)
    open(f"{out}/p{page:04d}.txt",'w').write(f"##PAGE {page}\n"+"\n".join(txt))
    return page
if __name__=='__main__':
    pdf,a,b,ncol,scale,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]),sys.argv[6]
    os.makedirs(out,exist_ok=True)
    with cf.ProcessPoolExecutor(4) as ex:
        for p in ex.map(run,[(pdf,p,ncol,scale,out) for p in range(a,b+1)]): pass
    print('done',out)
