"""Repaint foreground characters separately from the lighting of the scene."""
from PIL import Image, ImageOps
import numpy as np
from pipeline.faces import draw_heads

# Name, horizontal center and baseline in 160x120, visible source height,
# final size, mirror, three costume/face inks. Keep counters in front.
CAST = {
    'dock':[('pruitt',129,66,19,12,18,True,(6,10,7))],
    'tavern':[('hardtack',36,79,35,18,31,False,(2,10,7)),
              ('molly',132,67,28,13,25,True,(5,10,7)),
              ('parrot',89,46,15,12,15,False,(2,5,7))],
    'shop':[('quibble',113,68,23,13,21,True,(4,10,1))],
    'jungle':[('barnaby',90,95,49,12,43,True,(8,10,1))]
}

def characters(content,room,boot=False):
    layer=np.full((120,160),-1)
    for name,x,y,h,w,height,flip,inks in CAST.get(room,[]):
        file='barnaby-booted' if name=='barnaby' and boot else name
        im=Image.open(content/f'sprites/{file}.png').convert('RGBA')
        if flip: im=ImageOps.mirror(im)
        im=im.crop((0,0,im.width,h)).resize((w,height),Image.Resampling.NEAREST)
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
        # Clear the scaled source heads before drawing the narrower profiles.
        if name=='hardtack':
            layer[48:65,27:45]=-1
        if name=='molly':
            layer[42:56,126:139]=-1
        if name=='quibble':
            layer[47:61,107:120]=-1
        if name=='pruitt':
            layer[48:62,123:136]=-1
            layer[53:61,120:124]=7
        if name=='barnaby':
            # Side lighting keeps the back, trousers and boots visible in shade.
            for x,y1,y2,ink in [(92,68,72,8),(94,69,76,10),(91,73,78,9),
                                (90,74,81,9),(89,79,85,9),(93,78,84,9),
                                (93,86,91,8),(88,93,93,8),(92,93,93,8)]:
                layer[y1:y2+1,x]=ink
            if boot:
                layer[86:92,89]=8
                layer[92,86:90]=8
    draw_heads(layer,room)
    if room=="tavern":
        # Continue the grey wall under Molly’s nose through the old sprite.
        layer[52:56,128]=11
    if room=="dock":
        layer[51,126]=7  # Window showing through just above Pruitt’s brim.
    return layer.reshape(15,8,40,4).transpose(0,2,1,3).reshape(600,32)
