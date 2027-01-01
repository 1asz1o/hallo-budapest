# N031k – ellenőrző kivágás a lapképből: a hívószámhoz tartozó hasábrészlet (a hasábközöket a szódobozokból számolja)
import subprocess, re, os, sys
from PIL import Image
exec(open('N031g_lap_ocr.py').read().split("def feladatok")[0])
exec(open('N031i_lapsor.py').read())
def kivag(kotet,resz,p,szam,ncol,col,ki,y_nyers=None,fent=6,szel=None):
    t=lap(kotet,resz,p)
    if t is None: return False
    d=re.sub(r'\D','',szam if isinstance(szam,str) else '')
    if len(d)<4: return False
    c=t[t.d==d]
    if c.empty: c=t[t.d.str.endswith(d[-5:])&(t.d.str.len()>=len(d)-1)&(t.d.str.len()<=len(d)+1)]
    if c.empty: return False
    W=(t.left+t.width).max(); colw=W/ncol
    c=c.assign(hasab=(c.left+c.width)//colw+1)
    if len(c)>1 and (c.hasab==col).any(): c=c[c.hasab==col]
    if len(c)>1 and y_nyers is not None: c=c.iloc[(c.top-y_nyers).abs().argsort()[:1]]
    ph=c.iloc[0]
    G=hasabok(t,(kotet,resz,p)); bal=max([b for a,b in G if b<=ph.left]+[0]); jobb=min([a for a,b in G if a>=ph.left+ph.width]+[ph.left+ph.width+20])
    f,i=pdf_lap(kotet,resz,p)
    tmp=f'/tmp/kiv_{kotet}_{resz}_{p}'
    if not os.path.exists(tmp+'.png'):
        subprocess.run(['pdftoppm','-f',str(i),'-l',str(i),'-r','300','-gray','-png','-singlefile',f,tmp],check=True)
    im=Image.open(tmp+'.png')
    box=(int(max(0,bal-4)),int(max(0,ph.top-ph.height*1.5*fent)),int(jobb+4),int(ph.top+ph.height*1.5))
    im.crop(box).resize((int((box[2]-box[0])*0.5),int((box[3]-box[1])*0.5))).save(ki)
    return True
