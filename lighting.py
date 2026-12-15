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
    'jungle': {
        0:'081d1d 0c2b20 05131a 121527 0d1147 39211d 051525 08233a 090d35 151141',
        5:'1c532d 2b6e37',13:'458e41',6:'13155a 1b1b70 242588 0c3753',
        9:'4d2b1f 663a24 544231',8:'765e40 804c2b 9a7e55 9c6335',
        7:'bba16f f7e26d',3:'125471',1:'f7faff',2:'902721 691a1b'}
}

def relight(im,room,rgb):
    if room=='shop':
        art=Image.new('L',(160,120))
        shop(ImageDraw.Draw(art))
        return rgb[np.asarray(art)]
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

def shop(d):
    """Group props around the original click targets, leaving dark space behind Quibble."""
    box,line,point=d.rectangle,d.line,d.point
    box((0,0,159,119),0)
    box((0,0,159,5),9)
    line((0,6,159,6),8)
    for x in (0,24,96,148):
        box((x,7,x+2,87),6)
    for x in (32,48,64):
        line((x,63,x,87),6)
    box((4,30,23,33),8)
    # Recessed doorway and small four-pane window.
    box((5,34,22,88),9,outline=8)
    box((8,39,19,58),6,outline=0)
    line((13,39,13,58),0)
    line((8,48,19,48),0)
    box((17,64,18,66),7)
    point((10,43),1)
    # Shelves, bottles, books and shrunken head.
    for y in (28,44,60):
        box((29,y,95,y+2),9)
        line((29,y,95,y),8)
    for x,y,c in [(33,27,5),(40,27,4),(89,27,8),(55,43,4),(61,43,5),
                  (37,59,4),(50,59,5),(77,59,6)]:
        box((x,y-6,x+4,y),c)
        line((x+2,y-10,x+2,y-6),c)
        line((x+1,y-5,x+1,y-3),15)
    for x,y,c in [(32,43,2),(35,43,6),(38,43,5),(80,43,9),(83,43,8),(44,59,2)]:
        box((x,y-9,x+1,y),c)
        line((x,y-7,x+1,y-7),7)
    # The head hangs from the middle shelf.
    line((71,30,71,34),8)
    box((68,34,74,40),15)
    box((70,41,72,42),15)
    for x in (69,72):
        box((x,36,x+1,37),0)
    line((70,40,72,40),0)
    for x,y in [(46,43),(58,27),(63,59)]:
        box((x,y-5,x+7,y),9,outline=8)
        point((x+4,y-3),7)
    for x in (80,83):
        box((x,20,x+1,27),8)
    line((50,7,50,12),8)
    box((48,12,52,19),7)
    box((49,13,51,17),1)
    # Mounted swordfish against a plain wooden plaque.
    box((102,12,139,28),9,outline=8)
    d.polygon([(104,15),(110,19),(120,16),(122,12),(124,16),(128,19),
               (125,22),(114,22),(110,20),(104,24)],14)
    line((125,19,138,19),15)
    line((114,22,125,22),3)
    point((124,18),0)
    # Perspective boards, woven rug and patterned border.
    box((0,89,159,119),0)
    for x in range(-120,300,32):
        line((80+(x-80)//2,89,x,119),9)
    for y in (96,108): line((0,y,159,y),9)
    for pad,c in [(0,6),(2,8),(3,2)]:
        d.polygon([(46+pad,96+pad),(104-pad,96+pad),(116-pad,115-pad),(34+pad,115-pad)],c)
    d.polygon([(65,105),(75,101),(85,105),(75,110)],8)
    line((71,105,79,105),7)
    # Dark timber counter with a bright lip below the glass.
    box((81,69,142,88),9)
    box((79,68,144,70),8)
    for x in (84,98,112,126):
        box((x,74,x+11,84),9,outline=0)
        box((x+5,78,x+6,79),7)
    box((86,57,93,67),11,outline=3)
    box((85,55,94,56),8)
    for x,y in [(88,64),(91,61),(91,65)]:
        box((x,y,x+1,y+1),7)
    line((87,58,87,61),1)
    box((121,57,142,67),0,outline=3)
    line((123,59,123,62),1)
    d.ellipse((126,59,131,66),7)
    line((128,61,129,64),2)
    box((135,59,141,64),15)
    for x in (136,138,140): line((x,60,x,63),2)
