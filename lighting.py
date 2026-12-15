"""Room-specific VIC-II inks for the web game's flat pixel-art colors."""
import numpy as np
from PIL import Image, ImageDraw

# Preserve distinct shades of the same material at C64 resolution.
inks = {
    'dock': {
        0:'090836 060526 0e0c49 170d42 141127 3b1e1c 392b26 1c0e18 2a151a',
        6:'14115c 1c1873 25228b 3131a5',14:'4048bb 5566ce',
        9:'564030 683822',8:'795c3e 834a29 a06132 bd7d3f',10:'9d7d51',
        7:'fcca45 fde260 f8aa36 bfa068',1:'fffbf5 feef90 fff7ca',3:'70c6c3 369faa'},
    'tavern': {
        0:'2c100e 492014 391710 57100d 24131d 3e2a22 220a0b',
        9:'5b2b17 723a1d 805e3a',8:'8b4c25 a6632f c27f3e 98553e',
        11:'695445 513c31',12:'86705f 80777f',2:'791912 9d261a',
        6:'322483 3c339e',7:'eabc72 dcc187 d89d53',1:'f0dbaa ffef91'},
    'shop': {
        0:'041821 072737 201f1a 3a2419 383024 1b1514 0b3a51 291c17',
        6:'12576f 131859 241954 39216a',3:'1d7a8f 36a2aa',
        9:'4e2e1c 683d20 56442e',8:'9f6431 834e27 bd7f3f',
        7:'d59c53 bfa268 dac188 e9bc72',1:'efdcad f5da9c',2:'93291d 6c1d17'},
    'jungle': {
        0:'081d1d 0c2b20 05131a 121527 0d1147 39211d 051525 08233a 090d35 151141',
        5:'1c532d 2b6e37',13:'458e41',6:'13155a 1b1b70 242588 0c3753',
        9:'4d2b1f 663a24 544231',8:'765e40 804c2b 9a7e55 9c6335',
        7:'bba16f f7e26d',3:'125471',1:'f7faff',2:'902721 691a1b'}
}

def relight(im,room,rgb):
    image=im.resize((160,120),Image.Resampling.NEAREST)
    mapping={tuple(bytes.fromhex(c)):i for i,colors in inks[room].items() for c in colors.split()}
    for _,color in image.getcolors(160*120):
        if color not in mapping:
            mapping[color]=int(((rgb-color)**2).sum(axis=1).argmin())
    art=Image.new('L',image.size)
    art.putdata([mapping[c] for c in image.getdata()])
    d=ImageDraw.Draw(art)
    def door(x,y,w,h,body,trim):
        d.rounded_rectangle((x,y,x+w,y+h),radius=4,fill=body,outline=0)
        d.rectangle((x,y+h-5,x+w,y+h),body,outline=0)
        for u in range(x+3,x+w,3):
            d.line((u,y+3,u,y+h-1),trim)
        for v in (y+10,y+h-8):
            d.line((x,v,x+w,v),0)
        d.rectangle((x+w-3,y+h//2,x+w-2,y+h//2+2),7)
    if room=='dock':
        door(20,36,15,44,9,0)
        door(78,56,11,24,6,0)
        d.rectangle((83,59,86,64),3)
        d.line((83,59,85,59),7)
        d.rectangle((14,26,43,32),9,outline=0)
        for x in (17,19,21,24,28,30,32,34,37,40):
            d.line((x,28,x,30),7)

        # Keep the crescent and stars above the roofline.
        d.ellipse((141,8,150,23),1)
        d.ellipse((143,5,152,20),0)
        for x,y in [(56,6),(62,14),(72,8),(89,4),(96,13),(103,18),(120,8),(132,15),(155,6)]:
            d.point((x,y),15)
    elif room=='tavern':
        door(57,36,17,48,9,8)
        d.line((101,64,158,64),7)
        d.line((102,66,158,66),8)
        for x in range(104,158,10):
            d.line((x,70,x,83),8)
    elif room=='shop':
        # Teal boards catch light along one edge.
        for y in range(79):
            for x in range(160):
                if image.getpixel((x,y))==(18,87,111):
                    d.point((x,y),3 if x%7==1 else 6)
        d.line((82,61,142,61),7)
        for x in (85,99,113,127):
            d.rectangle((x,67,x+11,77),9,outline=8)
            d.rectangle((x+5,71,x+6,72),7)
    elif room=='jungle':
        for y in range(120):
            for x in range(160):
                color=image.getpixel((x,y))
                if color==(18,61,38): d.point((x,y),5)
                elif color==(19,21,90) and y<43 and (y<39 or (x+y)%2): d.point((x,y),0)
                elif color==(12,55,83): d.point((x,y),11)
        for x,y in [(19,37),(31,39),(48,42),(57,33),(74,48),(94,34),(101,41)]:
            d.point((x,y),15)
        door(119,64,13,26,0,9)
        d.line((104,62,151,62),9)
        for x,y in [(15,26),(35,30),(54,22),(93,26)]:
            for j in range(15):
                d.point((x-j//9,y+j),5 if j%4 else 0)
        for x in (35,39,41,44,47):
            d.line((x,64,x,66),0)
    return rgb[np.asarray(art)]
