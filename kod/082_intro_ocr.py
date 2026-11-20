# 082 – kötetek bevezető („tudnivalók”) oldalainak OCR-je teljes oldalas elrendezés-felismeréssel (tesseract --psm 3)
import sys,os,glob,re,subprocess,concurrent.futures as cf,cv2
os.environ['TESSDATA_PREFIX']='/home/claude/work/tessdata'
src,out,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.makedirs(out,exist_ok=True)
def one(j):
    pdf,lp,gp=j; o=f"{out}/p{gp:04d}.txt"
    if os.path.exists(o): return
    t=f"/tmp/io_{gp}"; subprocess.run(['pdfimages','-f',str(lp),'-l',str(lp),'-png',pdf,t],check=True)
    fs=sorted(glob.glob(t+'-*.png'),key=os.path.getsize); im=cv2.imread(fs[-1],0); im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); cv2.imwrite(t+'.png',im)
    txt=subprocess.run(['tesseract',t+'.png','-','-l','hun','--psm','3'],capture_output=True,text=True).stdout
    open(o,'w').write(txt); [os.remove(f) for f in glob.glob(t+'*')]
J=[]
for pdf in sorted(glob.glob(src+'/*.pdf')):
    m=re.search(r'_p(\d{4})-(\d{4})\.pdf$',pdf); x,y=int(m[1]),int(m[2])
    J+=[(pdf,g-x+1,g) for g in range(max(a,x),min(b,y)+1)]
with cf.ProcessPoolExecutor(2) as ex: list(ex.map(one,J))
print('ALLDONE',len(J))
