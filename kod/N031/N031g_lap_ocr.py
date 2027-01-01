# N031g – a név nélküli tételek lapjainak újra-olvasása a lapképről (pdftoppm 300 dpi + tesseract deu psm 4, TSV)
import pandas as pd, glob, re, os, sys, subprocess
F='/mnt/user-data/uploads/AI_BP_TELEFON/01_forras_pdf/'
DIR={('1929',''):'1929-05_betu-es-szaknevsor',('1936',''):'1936-05_beturendes',('1945','1945-10'):'1945-10_beturendes',
     ('1945','1945-10p'):'1945-10_potfuzet',('1946','1946-01p'):'1946-01_potfuzet',('1947',''):'1947-01_beturendes',
     ('1948',''):'1948-03_beturendes',('1949',''):'1949-12_beturendes',('1950',''):'1950-12_beturendes'}
def pdf_lap(kotet,resz,lap):
    for f in glob.glob(F+DIR[(kotet,resz)]+'/*.pdf'):
        a,b=map(int,re.search(r'_p(\d+)-(\d+)\.pdf',f).groups())
        if a<=lap<=b: return f,lap-a+1
    return None,None
def feladatok():
    E=pd.read_pickle('pontok/nevtelen_jeloltek3.pkl')
    E=E[E.kat.isin(['al_0','fo_0','folytatas_0'])]
    T=set()
    for _,r in E.iterrows():
        kotet=r.id[:4]; resz=r.resz if kotet in ('1945','1946') else ''
        T.add((kotet,resz,int(r.id.split('-')[1])))
    if os.path.exists('pontok/nevtelen_1929_szulo_nelkul.pkl'):
        for i in pd.read_pickle('pontok/nevtelen_1929_szulo_nelkul.pkl').id: T.add(('1929','',int(i.split('-')[1])))
    return sorted(T)
def egy(kotet,resz,lap):
    ki=f'ocr/{kotet}_{resz or "f"}_{lap:04d}'
    if os.path.exists(ki+'.tsv'): return
    f,i=pdf_lap(kotet,resz,lap)
    if not f: open(ki+'.nincs','w').close(); return
    tmp=f'/tmp/ocr_{kotet}_{resz}_{lap}'
    subprocess.run(['pdftoppm','-f',str(i),'-l',str(i),'-r','300','-gray','-png','-singlefile',f,tmp],check=True)
    subprocess.run(['tesseract',tmp+'.png',ki,'-l','deu','--psm','4','tsv'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    os.remove(tmp+'.png')
if __name__=='__main__':
    if sys.argv[1]=='lista':
        for k,r,l in feladatok(): print(k,r or '-',l)
    else:
        k,r,l=sys.argv[1],sys.argv[2],int(sys.argv[3]); egy(k,'' if r=='-' else r,l)
