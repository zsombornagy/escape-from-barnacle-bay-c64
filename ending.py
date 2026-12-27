"""Ending pictures drawn on the VIC-II's 160 by 120 multicolor grid."""
import numpy as np
from PIL import Image, ImageDraw


def stamp(d,x,y,rows):
    for j,row in enumerate(rows.split()):
        for i,c in enumerate(row):
            if c!='.':
                d.point((x+i,y+j),int(c,16))


def sea(ship):
    im=Image.new('L',(160,120))
    d=ImageDraw.Draw(im)
    # Thin horizontal streaks leave the silhouettes clear in the fog.
    rng=np.random.default_rng(42)
    for y,ink in [(0,6),(40,14),(43,6),(65,14),(86,6),(96,0)]:
        d.rectangle((0,y,159,119),ink)
    for y,ink in [(6,0),(24,14),(39,14),(45,14),(59,14),(68,6),(85,6),(94,0),(98,6),(111,6),(118,6)]:
        for _ in range(18):
            x=int(rng.integers(-20,155))
            d.line((x,y+int(rng.integers(-3,4)),x+int(rng.integers(3,27)),y),ink)
    for y in range(4,36):
        w=int((1-((y-20)/16)**2)*17)
        d.line((33-w,y,33+w,y),14)
    for y in (6,9,13,22,28,33):
        d.line((8,y,26,y),6)
        d.line((41,y,57,y),6)
    for y in (16,18,19,20,21,23,26):
        w=8-abs(y-20)
        d.line((33-w,y,33+w,y),3)
    for y in range(100,120,3):
        x=int(rng.integers(73,121))
        d.line((x,y,x+int(rng.integers(5,22)),y),14)
    for y in (10,12,24,25,29,31):
        d.line((11,y,26+y%8,y),6)
        d.line((39+y%5,y,56,y),6)
    for y in (51,54,57,61):
        d.line((5,y,17,y),14)
    d.polygon([(0,62),(24,59),(47,60),(80,65),(0,65)],14)
    if ship:
        # Bowsprit, standing rigging, furled sail and mast.
        d.line((68,30,132,0,156,36),0)
        d.polygon([(114,6),(152,4),(148,11),(139,8),(128,9),(120,13)],15)
        d.line((115,6,152,4),0)
        for x in (111,119,145):
            d.line((132,0,x,36),0)
        for y in range(9,36,5):
            d.line((132-round(y*21/36),y,132-round(y*13/36),y),0)
        d.rectangle((131,0,134,46),0)
        d.line((132,0,132,44),9)
        d.line((68,30,92,46),0,2)
        d.line((80,58,92,52),7)
        stamp(d,77,55,'07770 07070 07770 .000.')
        # Hull and strakes follow the waterline in shallow steps.
        d.polygon([(87,45),(159,40),(159,88),(99,88),(91,69)],0)
        for y in range(48,85,6):
            x=89+max(0,(y-50)//3)
            for u in range(x,160):
                v=y-(u-88)//14
                d.line((u,v,u,v+2),9)
                if y==54: d.point((u,v),8)
        for x in (128,144):
            stamp(d,x,69,'000000 077070 077070 000000 077070 077070 000000')
        # Lookout and lantern.
        stamp(d,100,16,"""
            .222222. .2000022 .0aaaa02 .0aaaa0. .0a0aa0. .aaaaa0.
            0aaaaa0. .00aaa0. .0aaaa0. .000000.
            .111111. .666666. .111111. .666666. .111111. .666666.
            .111111. .666666. .111111. .666666. .111111. .666666.
            .111111. .666666. .111111. .000000.
        """)
        d.line((100,17,107,17),2,2)
        d.line((97,33,101,33),10,2)
        for x in range(92,160,4):
            y=39-(x-92)//16
            d.line((x,y,x,y+7),0)
            d.line((x,y,x+3,y),8)
            d.line((x,y+6,x+3,y+6),9)
        stamp(d,94,29,'..7.. ..0.. .000. .070. .010. 70107 .070. .000. ..7..')
    # Dinghy and the cook at the tiller.
    d.polygon([(6,84),(53,84),(49,96),(13,96)],0)
    for y in range(85,95):
        inset=(y-84)//2
        d.line((9+inset,y,51-inset,y),9 if y!=90 else 0)
    for x in (18,26,35,44):
        d.line((x,87,x,94),0)
    d.line((7,85,52,85),8)
    d.line((9,86,51,86),8)
    for x in (12,22,34,47):
        d.line((x,96,x+5,96),14)
    actor=Image.new('L',(17,31),255)
    d=ImageDraw.Draw(actor)
    stamp(d,3,0,"""
        ...111. .11111. 111111. 11111.. .10111. ..1111. ..1111.
        ..0000. ..0aaa. ..0a0a. .00aaaa ..0aa0. ...aaa.
        ..0611. .06661. .06661. .06661. .066a1. .066aa. .06111.
        ..0111. ..0111. ..0111. ..0111. ..0111. ..0111. ..0111.
        ..0111. ..0111. ..0111. ..0111.
    """)
    d.line((9,19,16,30),9)
    d.line((8,19,12,22),10,2)
    if not ship: actor=actor.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    im.paste(actor,(23,54),actor.point(lambda c:255 if c<255 else 0))
    d=ImageDraw.Draw(im)
    d.line((38,83,48,83),3)
    stamp(d,40,75,'...3... ..333.. .33333. .31313. 3311133 3111113 3311133 .33333. 3333333')
    return im


def supper(source):
    # Pick actual source pixels, keeping the colours of forest, sea and
    # sand separate even where they have almost identical brightness.
    inks={
        6:'1d1057 211467 281a7a 2f238f 3931a6 4647ba 5b65cc',
        4:'2f1562 7c368e a24c9b 5a2682 411d74',
        10:'cb72b2 e89fcd',
        7:'fbd4ae f5d599 c09e6b dbbe88 feea8f f0d7a9 fdde63 fff2c4 fbc849',
        1:'fff4ea e7ddda c7bec1 d2dbec',
        5:'336a3d 4c8a44 74ac4e',
        9:'7b5b45 6c382e 854a32 55292c',
        8:'9f7c55 a06039 d59956 be7c44 f28733 da623a f7a93a e9b873',
        11:'362a4a 473c57 5e556b 7c7484',
    }
    lookup={bytes.fromhex(c):k for k,colors in inks.items() for c in colors.split()}
    im=Image.new('L',(160,120))
    pixels=np.asarray(source.resize((160,120),Image.Resampling.NEAREST))
    im.putdata([lookup.get(bytes(c),0) for c in pixels.reshape(-1,3)])
    d=ImageDraw.Draw(im)
    # Clear the reduced figures. Rebuild the shoreline under their hats.
    d.rectangle((47,54,119,99),9)
    d.line((0,0,159,0),0,5)
    d.rectangle((44,51,69,55),6)
    d.line((44,52,55,52),14)
    d.rectangle((47,54,77,74),6)
    d.rectangle((78,54,119,74),0)
    for y,x in [(58,58),(62,66),(69,49),(71,63)]:
        d.line((x,y,x+7,y),14)
    d.line((47,75,119,75),1)
    d.rectangle((48,76,119,84),8)
    d.rectangle((48,85,119,100),9)
    for x in (51,75,90,101,113):
        d.line((x-5,100,x+5,100),0)
    d.polygon([(40,104),(69,104),(69,108),(87,108),(80,119),(33,119)],9)
    for x in (78,87,96,105,114):
        stamp(d,x,46,'...55... ..55..55 .55.555. 5...5...')
    for x in (83,92,109,117):
        stamp(d,x,53,'..55. .55.. 55...')
    for x,y in [(15,9),(53,6),(72,14),(101,15),(119,8),(32,5)]:
        d.point((x,y),1)
    # Palm and the sign on the right.
    for y in range(32,110):
        x=132-(y-32)**2//660
        d.line((x-2,y,x+1,y),0)
        if y%5:d.line((x-1,y,x,y),8)
    for x,y in [(115,29),(119,44),(125,17),(143,22),(151,31),(141,45)]:
        d.line((132,30,x,y),5,2)
    d.rectangle((143,79,158,88),9)
    d.line((150,87,150,106),0,2)
    stamp(d,145,80,'.......7... ........7.. .........7. 77777777777 .........7. ........7.. .......7...')
    # Fennimore, reaching over the pot with his spoon.
    stamp(d,47,55,"""
        ...111. .11111. 111111. 11111.. .10111. ..1111. ..1111.
        ..0000. ..0aaa. ..0a0a. .00aaaa ..0aa0. ...aaa.
        ..6611. .06661. .06661. .066666 .066666 .06111.
        ..6111. ..6111. ..6111. ..6111. ..6111. ..6111. ..6111.
        ..0111. ..0111. ..0111. ..0111. ..0111. ..1111. ..1111.
        ..00.0. ..00.0. ..00.0. ..00.0. ..00.00 .000.00
    """)
    d.line((55,72,61,59),0)
    d.line((51,69,51,80),6)
    d.line((54,72,56,69),10,2)
    # Red coat, green dress, white beard and the merchant's high collar.
    for x,y,coat in [(76,64,2),(90,65,5),(101,65,8),(113,65,4)]:
        d.polygon([(x-2,y+7),(x+2,y+7),(x+4,87),(x-3,87)],coat)
        for u in (x-2,x+2):
            d.line((u,87,u,98),0,2)
            d.line((u-2,99,u,99),0)
        d.line((x-2,y+9,x-5,y+15),coat,2)
        d.line((x-5,y+15,x-6,y+17),10)
        stamp(d,x-4,y,'.000000. 00000000 0aaaa000 .a0aa000 aaaaa000 .0aaa00. .aaa00.. ..aaa...')
    stamp(d,70,59,'...000..000. ..0000000200 .0070000200. 0077700000.. 00070000000. .000000000..')
    stamp(d,72,69,'0aa00.. .0000.. .000... .00....')
    stamp(d,71,61,'.2222222. 222272222 220777022 .2222222. .0000000.')
    d.line((76,74,78,87),7)
    d.line((73,82,79,82),0,2)
    d.polygon([(89,79),(85,98),(95,98),(91,79)],5)
    stamp(d,97,63,'.11111. 1111111 1aaaa11 .a0aa11 aaaaa11 .00aa11 .11111. 11111.. 1111... 111.... .1.....')
    d.line((105,73,106,98),0)
    d.line((100,77,102,83),9,2)
    d.line((97,85,104,85),0)
    d.line((88,75,90,79),10,2)
    d.line((90,79,92,74),10)
    d.line((86,83,93,83),0)
    d.line((90,64,92,60),9,3)
    d.line((92,62,93,72),9,2)
    d.line((86,77,83,81),10)
    d.line((71,74,69,79),10)
    stamp(d,108,62,'....00.. ...0000. ..00.00. .00..00. ...aa00. 0000a00. .00aa00.')
    d.line((110,72,112,78),7)
    d.line((112,78,114,72),7)
    # Pruitt waits by the sign.
    d.rectangle((135,66,142,77),0)
    d.rectangle((135,78,142,99),9)
    stamp(d,135,66,'...444.. ..44444. .4444444 44444444 .aaa00.. .a0a00.. aaaa00.. .0aa00.. ..aa0...')
    d.polygon([(138,74),(141,74),(142,90),(135,90)],6)
    d.line((137,77,133,83),6,2)
    d.line((133,83,131,84),10)
    d.line((136,85,141,85),0)
    for x in (136,140):d.line((x,90,x+1,99),0,2)
    for x,y in [(68,78),(82,78),(94,79),(106,78),(131,80)]:
        stamp(d,x,y,'11111 66666 .111. ..0..')
    # Iron pot, rim, rising steam and logs.
    d.polygon([(55,83),(70,83),(68,95),(65,98),(60,98),(56,95)],0)
    d.line((55,83,70,83),15)
    d.line((57,84,68,84),13)
    d.line((57,86,58,93),11)
    d.line((66,95,68,88),11)
    for x in (60,65):
        d.line((x,81,x-1,78,x,75,x,73),15)
    for x in range(57,70,3):
        stamp(d,x,96,'.8. .78 878 717 777 888')
    d.line((54,102,72,102),0,2)
    d.rectangle((71,102,83,109),9)
    stamp(d,73,102,'2.2....2.2 222.11.222 .2.2222.2. ..222222.. .22022022. 2.2....2.2')
    return im


def encode(art,rgb):
    cells=np.array(art).reshape(15,8,40,4).transpose(0,2,1,3).reshape(600,32)
    # Preserve small features when four or more nonblack inks share a cell.
    priority=np.array([0,5,4,2,2,2,1,3,2,1,8,1,1,3,1,1])
    out=bytearray()
    screen=bytearray()
    color=bytearray()
    for cell in cells:
        count=np.bincount(cell,minlength=16)
        inks=[0,*np.argsort(-(count*priority),kind='stable')[:3]]
        palette=rgb[inks]
        codes=((rgb[cell,None]-palette)**2).sum(axis=2).argmin(axis=1)
        out.extend(bytes((codes.reshape(8,4)@[64,16,4,1]).astype('uint8')))
        screen.append(16*inks[1]+inks[2])
        color.append(inks[3])
    return bytes(out+screen+color)
