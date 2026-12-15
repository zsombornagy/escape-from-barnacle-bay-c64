"""Repaint foreground characters separately from the lighting of the scene."""
from PIL import Image, ImageOps, ImageFilter
import numpy as np

# Name, horizontal center and baseline in 160x120, visible source height,
# final size, mirror, three costume/face inks. Keep counters in front.
CAST = {
    'dock':[('pruitt',129,66,19,14,20,True,(6,10,7))],
    'tavern':[('hardtack',36,79,35,20,34,False,(2,10,7)),
              ('molly',132,67,28,15,27,True,(5,10,7)),
              ('parrot',89,46,15,14,17,False,(2,5,7))],
    'shop':[('quibble',113,68,23,15,23,True,(4,10,1))],
    'jungle':[('barnaby',90,95,49,14,47,True,(8,10,1))]
}

def characters(web,room,boot=False):
    layer=np.full((120,160),-1)
    for name,x,y,h,w,height,flip,inks in CAST.get(room,[]):
        file='barnaby-booted' if name=='barnaby' and boot else name
        im=Image.open(web/f'art/sprites/{file}.png').convert('RGBA')
        if flip: im=ImageOps.mirror(im)
        im=im.crop((0,0,im.width,h)).resize((w,height),Image.Resampling.NEAREST)
        alpha=Image.new('L',(160,120))
        alpha.paste(im.getchannel('A'),(x-w//2,y-height))
        # One multicolor pixel of outline, clipped at the counter.
        edge=np.asarray(alpha.filter(ImageFilter.MaxFilter(3)))>0
        edge[y:]=False
        layer[edge]=0
        for j in range(height):
            for i in range(w):
                r,g,b,a=im.getpixel((i,j))
                if not a: continue
                ink=0
                if name=='parrot':
                    ink=7 if r>200 else 5 if g>r else 2 if r>100 else 0
                elif b>r+22 or g>r*1.6 or (name=='hardtack' and r>110 and g<55):
                    ink=inks[0]
                elif (r>180 and g>160) or (r==161 and b==168):
                    ink=inks[2]
                elif name=='hardtack' and r>=190 and g>=120 and b<100:
                    ink=7
                elif r>=160 and g>=90:
                    ink=inks[1]
                elif name=='barnaby' and r>100:
                    ink=8
                elif name=='hardtack' and r>=90 and g<32:
                    ink=2
                layer[j+y-height,i+x-w//2]=ink
        # Reinstate small facial details lost to horizontal sampling.
        details={
            'pruitt':[(4,2,7),(4,7,0),(9,17,7)],
            'hardtack':[(12,9,10),(13,9,0),(14,9,10),(12,10,10),
                        (13,10,10),(12,14,7),(13,14,7)],
            'molly':[(4,8,0),(5,5,8),(6,4,8),(7,4,8),(8,3,8)],
            'parrot':[(10,2,0),(11,2,7),(6,8,2),(5,9,2)],
        }
        for u,v,ink in details.get(name,[]):
            layer[y-height+v,x-w//2+u]=ink
    return layer.reshape(15,8,40,4).transpose(0,2,1,3).reshape(600,32)
