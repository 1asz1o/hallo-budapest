import cv2,numpy as np
def rule_columns(gray,ncol=3):
    """Hasábhatárok a függőleges elválasztó vonalak alapján (1929-es tördelés). Visszaad: vágási x-ek listája vagy None."""
    h,w=gray.shape
    bw=cv2.threshold(gray,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)[1]
    body=bw[int(h*.15):int(h*.92)]
    k=cv2.getStructuringElement(cv2.MORPH_RECT,(1,max(40,body.shape[0]//12)))
    v=cv2.morphologyEx(body,cv2.MORPH_OPEN,k)                 # csak a hosszú függőleges vonalak maradnak
    prof=v.sum(0)/255.0/body.shape[0]                          # a magasság mekkora részén van vonal
    prof=np.convolve(prof,np.ones(5),'same')
    ink=np.convolve((body>0).sum(0).astype(float),np.ones(9)/9,'same'); xs=np.where(ink>ink.max()*.05)[0]; L,R=xs[0],xs[-1]
    cuts=[max(0,L-10)]
    for kk in range(1,ncol):
        c=L+(R-L)*kk/ncol; a,b=int(c-(R-L)*.07),int(c+(R-L)*.07)
        x=a+int(np.argmax(prof[a:b]))
        if prof[x]<0.25: return None                           # nincs elég hosszú vonal
        cuts.append(x)
    cuts.append(min(w,R+10))
    return cuts
