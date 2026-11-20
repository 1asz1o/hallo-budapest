import sys,os,glob,subprocess,cv2,json,concurrent.futures as cf
import exp
PDF=glob.glob('/mnt/user-data/outputs/AI_BP_TELEFON/01_forras_pdf/1929*/*.pdf')[0]; OUT='/home/claude/work/full/1929sz'; os.makedirs(OUT,exist_ok=True)
def one(pg):
    try:
        tmp=f'/tmp/b29_{pg}'; subprocess.run(['pdfimages','-f',str(pg),'-l',str(pg),'-png',PDF,tmp],check=True)
        fs=sorted(glob.glob(tmp+'-*.png'),key=os.path.getsize); raw=cv2.imread(fs[-1],0)
        for f in fs: os.remove(f)
        exp.page(raw,pg,{},OUT)
    except Exception as e: json.dump(dict(page=pg,error=repr(e)[:300],cols=[]),open(f'{OUT}/p{pg:04d}.json','w'))
    return pg
if __name__=='__main__':
    todo=[p for p in range(485,817) if not os.path.exists(f'{OUT}/p{p:04d}.json')]
    with cf.ProcessPoolExecutor(4) as ex: list(ex.map(one,todo))
    print('ALLDONE')
