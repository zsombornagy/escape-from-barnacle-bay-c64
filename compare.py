"""Render the web plates, decoded cartridge and an offline VIC-II color study."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# Unfiltered PAL RGB values sampled from the VICE gameplay capture.
pal = np.array([(0,0,0),(255,255,255),(175,60,88),(126,243,214),
                (170,64,245),(98,213,50),(44,61,236),(255,255,70),
                (183,99,30),(119,83,0),(238,123,149),(98,98,98),
                (148,148,148),(183,255,134),(115,133,255),(205,205,205)])
cart=Path('barnacle.crt').read_bytes()

def decode(i):
    start=64+(4+i)*8208+16
    bank=np.frombuffer(cart[start:start+6000],np.uint8)
    cells=bank[4800:5400]
    inks=np.stack([cells*0,cells>>4,cells&15,bank[5400:]],axis=1)
    codes=bank[:4800].reshape(600,8,1)>>[6,4,2,0]&3
    return inks[np.arange(600)[:,None,None],codes]

def study(im):
    # Average horizontally, sample vertically to retain single-scanline details.
    small=im.resize((320,120),Image.Resampling.NEAREST).resize((160,120),Image.Resampling.BOX)
    src=np.asarray(small,dtype=float)
    r,g,b=src.transpose(2,0,1)
    # Keep foliage distinct from gray rocks in deep shade.
    src[:,:,1]+=np.where((g>r*1.25)&(g>b),g*.22,0)
    src=src.reshape(15,8,40,4,3).transpose(0,2,1,3,4).reshape(600,32,3)
    # Project each pixel onto segments between pairs of available inks.
    # Penalize high contrast pairs so flat surfaces retain their shape.
    def mix(a,b):
        v=b-a
        u=src[:,:,None,:]-a
        t=np.clip((u*v).sum(-1)/np.maximum((v*v).sum(-1),1),0,1)
        error=((u-t[...,None]*v)**2).sum(-1)+0.14*t*(1-t)*(v*v).sum(-1)
        return error,t
    old=[np.zeros(600,dtype=int)]
    best=(src**2).sum(-1)
    a=b=np.zeros((600,32),dtype=int)
    weight=np.zeros((600,32))
    for _ in range(3):
        scores=np.broadcast_to(best[:,:,None],(600,32,16)).copy()
        for ink in old:
            cost,_=mix(pal[ink,None,None,:],pal)
            scores=np.minimum(scores,cost)
        new=scores.sum(axis=1).argmin(axis=1)
        for ink in old:
            cost,t=mix(pal[ink,None,None,:],pal[new,None,None,:])
            better=cost[:,:,0]<best
            a=np.where(better,ink[:,None],a)
            b=np.where(better,new[:,None],b)
            weight=np.where(better,t[:,:,0],weight)
            best=np.minimum(best,cost[:,:,0])
        old.append(new)
    threshold=(np.tile([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]],(2,1)).reshape(1,32)+.5)/16
    weight=np.where(a>b,1-weight,weight)
    a,b=np.minimum(a,b),np.maximum(a,b)
    weight=np.clip((weight-.15)/.7,0,1)
    return np.where(weight>threshold,b,a).reshape(600,8,4)

def render(cells):
    assert all(len(set(c.flat)-{0})<=3 for c in cells)
    pixels=cells.reshape(15,40,8,4).transpose(0,2,1,3).reshape(120,160)
    return Image.fromarray(pal[pixels].astype('uint8')).resize((640,240),Image.Resampling.NEAREST)

out=Image.new('RGB',(2000,1860),'#101320')
draw=ImageDraw.Draw(out)
def label(x,y,text,size=24,color='#f2eddc'):
    font=ImageFont.truetype('DejaVuSans.ttf',size)
    draw.text((x,y),text,font=font,fill=color)
label(20,12,'Barnacle Bay   /   Room study',34)
for x,title in zip((20,680,1340),('Web original   ·   320 × 150','Cartridge   ·   160 × 120','Color study   ·   160 × 120')):
    label(x,69,title,23,'#8ce3c6')
for i,name in enumerate(['beach','dock','tavern','shop','jungle']):
    y=112+i*345
    im=Image.open(f'_inbox/escape-from-barnacle-bay/docs/art/room-{name}.png').convert('RGB')
    label(20,y,name.capitalize(),20)
    out.paste(im,(20,y+31))
    out.paste(render(decode(i)),(680,y+31))
    out.paste(render(study(im)),(1340,y+31))
label(20,1836,'Both C64 columns use the same VICE PAL palette and cell limits. The study is a preview only.',16)
out.save('room-study.png')
