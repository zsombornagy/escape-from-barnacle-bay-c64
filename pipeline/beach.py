"""Two art directions for the opening beach, in VIC-II ink indices."""
from pipeline.depth import palm_center
import numpy as np
from PIL import Image, ImageDraw

def paint(im, style, change=None, sway=False):
    warm=style=='afterglow'
    canvas=Image.new('L',(160,120))
    d=ImageDraw.Draw(canvas)
    # Sky bands, with a narrow transition at each change of ink.
    bands=([(0,14),(17,4),(27,10),(38,8),(43,7)] if warm else
           [(0,0),(22,6),(33,4),(40,10),(45,8)])
    for top,col in bands:
        d.rectangle((0,top,159,47),col)
        if top:
            for x in range(160):
                d.point((x,top-1-x%2),col)
    if warm:
        for x,y,w in [(0,22,17),(14,24,17),(65,19,21),(69,21,10),(45,29,8),(3,31,20)]:
            d.line((x,y,x+w,y),10 if y<26 else 8)
    else:
        for x,y in [(5,16),(15,6),(24,17),(32,13),(43,4),(55,18),(63,10),(78,6),
                      (85,16),(95,11),(110,8),(123,4),(139,7),(151,3),(72,20),(9,20)]:
            d.point((x,y),15)
        for x,y in [(37,8),(58,14),(101,15)]:
            d.line((x-1,y,x+1,y),14)
            d.line((x,y-2,x,y+2),14)
            d.point((x,y),1)
    d.ellipse((25,31 if warm else 36,39,55),1 if warm else 7)
    d.polygon([(43,47),(48,42),(51,43),(57,32),(60,36),(64,35),(71,42),(83,40),(83,48)],0)
    d.polygon([(51,46),(57,33),(55,43)],6 if warm else 11)
    # Horizontal ripples are deliberately sparse outside the reflection.
    d.rectangle((0,47,159,119),6 if warm else 0)
    d.line((0,47,85,47),3 if warm else 14)
    rng=np.random.default_rng(42)
    for y in range(49,82):
        for _ in range(3 if y<58 else 1):
            x=int(rng.integers(0,85))
            d.line((x,y,x+int(rng.integers(1,8)),y),14 if warm else 6)
    d.polygon([(76,52),(85,40),(89,31),(98,21),(101,15),(108,17),(114,13),
               (126,16),(135,10),(151,16),(159,22),(159,79),(76,79)],0)
    for i,w in enumerate((16,12,15,9,10,7,9,6,6,4,5,3)):
        y=48+i*2
        x=32-w//2+(i%3)-1
        d.line((x,y,x+w,y),7 if i<6 else 10)
    # The original room defines the shoreline, path, canopy and puzzle states.
    src=im.resize((160,120),Image.Resampling.NEAREST)
    sands={'c09e6b':8 if not warm else 10,'7b5b45':9 if not warm else 8,
           '5b3f3a':11 if not warm else 9,'9f7c55':9,'dbbe88':7,'f0d7a9':7,
           'f5d599':7,'d89672':10,'a5b7e5':3,'e7ddda':1}
    greens={'1a2831':0,'1f3933':0,'264f38':5 if warm else 0,
            '336a3d':5,'4c8a44':5 if not warm else 13,'74ac4e':13,'a8cb5d':13}
    wood={'55292c':0,'6c382e':9,'a06039':8,'d59956':7,'fbc849':7,'feea8f':7,
          '431f2c':0,'412b34':0,'29112d':0,'22133a':0,'b93d31':2,'854a32':9}
    for y in range(120):
        for x in range(160):
            r,g,b=src.getpixel((x,y))
            c='%02x%02x%02x'%(r,g,b)
            if x>=78 and y<74 and c in ('16122f','181b30','1a2831','1f3933'):
                ink=0
            elif c in greens:
                ink=greens[c]
                if c=='264f38' and not warm and (x+y)%3==0: ink=5
            elif y<72 and (x<76 or (x<90 and b>r*2 and b>g*2)):
                continue
            elif y<82 and x<76 and b>r*2 and b>g*2:
                continue
            elif c in sands: ink=sands[c]
            elif c in wood: ink=wood[c]
            elif x>75 and y<74 and b>r*1.6:
                continue
            elif r>150 and g<80: ink=2
            elif b>r and r>=60: ink=11
            elif r>=160: ink=7
            else: ink=0
            d.point((x,y),ink)
    # Keep the sand clear of the skin-coloured fleck at nose height.
    if not warm:
        d.point((60,82),8)
    # High-contrast features that otherwise shrink to a single noisy cell.
    def stamp(x,y,rows):
        for j,row in enumerate(rows):
            for i,ch in enumerate(row):
                if ch!='.': d.point((x+i,y+j),int(ch,16))
    # Gunwale, plank seams and lock. Leave the patchable hole unobstructed.
    d.line((7,83,50,83),7)
    d.line((9,85,47,85),8)
    d.line((10,90,47,90),0)
    d.line((12,95,44,95),0)
    for x in (17,26,38,44):
        d.line((x,86,x,94),0)
    # Canopy highlights, hanging vines and the shaded trail.
    for x,y in [(86,46),(91,39),(94,34),(111,40),(116,37),(123,48),
                (84,54),(113,56),(117,51),(93,49),(145,42),(153,38)]:
        stamp(x,y,['..55.','.55.5','5..5.'])
    for x,y in [(93,49),(90,54),(109,44),(112,52)]:
        d.line((x,y,x+1,y+11),5)
        d.point((x-1,y+6),5)
    d.line((89,70,94,58),9)
    d.line((112,70,108,58),9)
    d.polygon([(93,76),(101,64),(104,70),(109,76)],9)
    d.line((98,72,102,72),8)
    d.line((95,76,106,76),8)
    d.line((99,69,101,68),8)
    # The palm is outlined against the jungle, with a banded trunk.
    for y in range(31,110):
        x=palm_center(y)
        # Erase the wider source trunk outside the five-column depth mask.
        if y>=70:
            d.line((x-5,y,x-3,y),0 if y<75 else 11 if y==109 else 9)
        d.line((x-2,y,x+2,y),0)
        d.line((x-1,y,x+1,y),9 if y%6 else 0)
        if y%6 not in (0,1): d.point((x-1,y),8)
    fronds(d,sway)
    if change!="bare":
        stamp(129,31,['.00.00.','0880980','0890990','.00.00.'])
    if change!="unlocked":
        stamp(2,85,['.000.','.070.','.070.','77777','77077','77077','77777','00000'])
    if change!="plugged":
        stamp(29,87,['000','000'])
    else:
        stamp(29,87,['888','888'])
    if change=='launched':
        # Bare sand and two shallow furrows left by the keel.
        d.rectangle((4,80,51,98),8 if not warm else 10)
        d.line((11,97,16,80),9)
        d.line((37,97,40,80),9)
        d.line((4,80,30,80),7)
    # Cover the original crab and its shadow, including the vacated sand.
    d.rectangle((66,91,84,102),9)
    if change not in ('fed','bottle'):
        # Red claws, two eye stalks and a highlighted shell.
        stamp(66,84,[
            '0200......0020',
            '2202......2022',
            '20020100102002',
            '22220100102222',
            '02200200200220',
            '00222222222200',
            '0002aaaaaa2000',
            '00222222222200',
            '02022222222020',
            '20022200222002',
            '00202222220200',
            '02020000002020',
            '2.2........2.2',
            '..2........2..',
        ])
    if change!="bottle":
        # At row 96 the VIC-II gets a fresh set of three inks. Swap
        # the cork's orange for white paper, keeping green glass and sand.
        stamp(80,89,[
            '.88.',
            '.88.',
            '.55.',
            '.55.',
            '.55.',
            '.55.',
            '5555',
            '1555',
            '5115',
            '5115',
            '5115',
            '5555',
            '0000',
        ])
    if change!="stick":
        d.line((94,110,106,106),0,2)
        d.line((94,109,106,105),7)
        d.line((103,106,105,102),0)
    if change=="fallen":
        stamp(117,101,['.0000.','088990','089990','099000','099990','.0000.'])
    # Small arrow reads at joystick distance even when the lettering cannot.
    d.rectangle((143,80,156,87),0)
    d.line((145,84,156,84),7)
    d.polygon([(152,81),(156,84),(152,87)],7)
    d.line((145,88,155,88),8)
    return np.asarray(canvas)


def fronds(d,sway):
    """Bend only the outer leaves, leaving the crown and coconuts fixed."""
    for end,mid in [((110,34),(119,24)),((114,56),(121,30)),((120,15),(126,17)),
                    ((141,10),(134,17)),((154,29),(146,21)),((149,49),(145,31))]:
        for t in np.linspace(0,1,25):
            x,y=[round((1-t)**2*a+2*t*(1-t)*b+t*t*c)
                 for a,b,c in zip((132,30),mid,end)]
            if sway and t>0.3: x+=1
            d.line((x,y,x-1,y+max(1,round(4*(1-t)))),5)
            d.point((x,y),13)
