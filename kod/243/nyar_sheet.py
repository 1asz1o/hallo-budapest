
from PIL import Image, ImageDraw, ImageFont
import os, pandas as pd
FONT=ImageFont.truetype('arial.ttf',19); FB=ImageFont.truetype('arialbd.ttf',19)
def sheet(rows, out, W=1000):
    blocks=[]
    for n,(rid,label) in enumerate(rows,1):
        im=Image.open(f'nyar/crops/{rid}.png').convert('RGB')
        sc=W/im.width; im=im.resize((W,int(im.height*sc)),Image.LANCZOS)
        lines=[f'[{n}] {rid}']+label.split('\n')
        th=26*len(lines)+6
        b=Image.new('RGB',(W,im.height+th),'white'); b.paste(im,(0,0)); d=ImageDraw.Draw(b)
        for j,l in enumerate(lines): d.text((6,im.height+4+26*j),l,fill=(190,0,0) if j else (0,0,160),font=FB if j==0 else FONT)
        d.line([(0,b.height-1),(W,b.height-1)],fill=(0,0,0),width=3)
        blocks.append(b)
    H=sum(b.height for b in blocks); S=Image.new('RGB',(W,H),'white'); y=0
    for b in blocks: S.paste(b,(0,y)); y+=b.height
    S.save(out); return out
