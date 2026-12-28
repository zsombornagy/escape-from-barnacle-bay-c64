"""Barnaby's clearing. Coordinates and colors are native VIC-II multicolor pixels."""
from random import Random
from PIL import Image, ImageDraw

def clearing():
    im=Image.new('L',(160,120))
    d=ImageDraw.Draw(im)
    line,box,dot,oval,poly=d.line,d.rectangle,d.point,d.ellipse,d.polygon
    rng=Random(134)
    # Sky behind the trees. Leave room around the moon for a dark silhouette.
    box((0,35,159,78),6)
    for x in range(160):
        top=32+round(3*((83-x)/40)**2)
        line((x,top,x,top+4),0)
        for y in range(top,top+5):
            if y>=top+3 or (x+y)%2 and y>top: dot((x,y),6)
    oval((78,15,87,29),1)
    oval((79,19,80,21),15)
    for x,y in [(15,29),(19,36),(32,30),(38,24),(49,39),(62,22),(69,29),
                (73,38),(91,17),(97,31),(104,24),(111,40),(120,16),(149,35)]:
        dot((x,y),15)
    for x,y in [(42,35),(65,26),(94,34)]:
        line((x-1,y,x+1,y),14)
        line((x,y-2,x,y+2),14)
        dot((x,y),1)
    # The far palms are almost entirely in silhouette.
    for x,y in [(57,43),(68,47),(90,42),(109,53)]:
        line((x,y,x+3,72),0,2)
        for u,v in [(-8,6),(-6,0),(-2,-4),(5,-1),(8,5)]:
            line([(x,y),(x+u//2,y+v//2-2),(x+u,y+v)],0,2)
    for x in range(-4,164,5):
        y=rng.randrange(53,64)
        oval((x-6,y,x+7,y+20),0)
    box((0,68,159,119),0)
    for y in (60,68,75):
        for x in range(-3,160,6):
            v=y+rng.randrange(-3,4)
            oval((x-5,v,x+6,v+11),0)
            for u in (-1,1):
                line([(x,v+4),(x+u,v+2),(x+u*3,v+1),(x+u*4,v+2)],11)
            if y==60: dot((x-1,v+2),14)
    oval((81,57,98,78),0)

    # Trunks and roots. A narrow edge faces the opening in the canopy.
    for x,lean,w in [(6,6,6),(28,-4,4),(51,4,3),(98,-4,4),(155,-4,5)]:
        side=1 if x<83 else -1
        for y in range(83):
            cx=x+round(lean*(1-y/82)**2)
            half=w+max(0,y-74)//2
            line((cx-half,y,cx+half,y),0)
            if y%19<15: dot((cx+side*(half-1),y),11)
            if y%31<18: dot((cx-side*2,y),11)
        line([(x-2,76),(x-5,82),(x-10,85)],11)
        line([(x+2,74),(x+5,81),(x+9,83)],11)
    # Layered foliage. Draw only the edges that catch light.
    for x in range(-6,166,6):
        y=rng.randrange(1,8) if 58<x<96 else rng.randrange(9,20)
        oval((x-9,-6,x+9,y+6),0)
        for v in range(y,-2,-5):
            u=x+rng.randint(-3,3)
            for sign in (-1,1):
                w=rng.randint(3,7)
                h=rng.randint(2,5)
                line([(u,v),(u+sign*(w//2),v-h),(u+sign*w,v-h+1)],5)
                if rng.randrange(2): line((u+sign,v,u+sign*(w//2),v-h+1),5)
            if rng.randrange(5)==0: dot((u+2,v-3),13)
    for x,y in [(17,44),(36,31),(46,41),(62,29),(93,43),(102,35),(151,40)]:
        line((x,10,x,y),5)
        for v in range(17,y-1,8):
            line((x,v,x-2,v-3),5)
            line((x+1,v+2,x+2,v),5)

    # Break up the lower canopy with irregular leaf fans.
    for x,y in [(4,14),(24,17),(39,10),(53,18),(73,6),(90,9),(114,17),(149,12)]:
        for i in range(8):
            u,v=x+rng.randint(-6,6),y+rng.randint(-5,5)
            poly([(u,v),(u+3,v-2),(u+4,v),(u+1,v+2)],5)
            dot((u+2,v),0)

    # Dirt path, hut and wooden steps.
    poly([(0,95),(82,95),(113,86),(120,85),(129,85),(106,99),(79,105),(0,106)],9)
    line([(0,95),(82,95),(116,86)],8)
    for x in range(3,83,9):
        y=rng.randint(97,103)
        line((x,y,x+rng.randrange(1,5),y),8)
    box((103,46,149,84),9,outline=0)
    for x in range(105,149,4):
        line((x,51,x,83),0)
        if x%3: line((x+1,60,x+1,79),8)
    box((117,58,136,84),0)
    box((119,62,134,83),9)
    for x in range(121,134,3): line((x,62,x,83),0)
    box((119,76,134,77),0)
    dot((132,72),7)
    for y in [85,88,91]:
        line((113-(y-85),y,133-(y-85),y),8)
        line((113-(y-85),y+1,133-(y-85),y+1),9)
    box((105,51,116,65),0)
    box((106,52,115,63),7)
    for x in range(106,116,3):
        line((x,52,x,63),8)
    line((106,57,115,57),8)
    box((139,18,144,36),11,outline=0)
    line((138,19,145,19),12)
    poly([(98,50),(125,13),(154,50)],9)
    for x in range(99,154):
        top=15+abs(x-125)*35//28
        bottom=rng.randint(47,53)
        line((x,top,x,bottom),8 if x<125 else 9)
        if top+6<bottom:
            line((x,top,x,top+rng.randint(1,5)),8 if x>125 else 10)
            if rng.randrange(3)==0: line((x,top+4,x,top+rng.randint(6,12)),9 if x<125 else 8)
            if x%4==0: line((x,bottom-5,x,bottom),9)
    line([(99,49),(125,13),(153,49)],10)
    for x in range(106,148,3):
        y=18+abs(125-x)*35//28
        if y<42:
            line((x,y,x-1,y+rng.randint(3,8)),9 if x<125 else 8)
    # Single sock drying on the thatch.
    box((136,30,138,35),1)
    box((135,35,138,36),1)
    line((136,31,138,31),2)

    # The sign uses hand-set 3x5 letters.
    box((41,66,43,86),9)
    box((31,51,53,69),0)
    box((32,52,52,59),8)
    box((32,61,52,68),8)
    letters={'K':'55655','E':'74747','P':'75744','O':'75557','U':'55557','T':'72222','!':'22202'}
    for word,y in [('KEEP',53),('OUT!',62)]:
        for i,c in enumerate(word):
            for j,b in enumerate(letters[c]):
                for k in range(3):
                    if int(b)&(4>>k): dot((35+i*4+k,y+j),0)
    # Repeated mushrooms echo the red caps from the original foreground.
    for x,y in [(9,90),(14,87),(59,116),(65,114),(133,111),(146,91),(150,89)]:
        line((x,y-3,x,y),15)
        line((x-1,y,x+1,y),9)
        line((x-2,y-4,x+2,y-4),2)
        line((x-1,y-5,x+1,y-5),2)
        dot((x-1,y-4),1)
    for x,y in [(2,115),(22,112),(35,114),(77,113),(113,106),(141,103),(156,114),(155,83),(22,85),(73,84)]:
        for u in range(-4,5,2):
            line((x,y,x+u,y-rng.randint(2,7)),5)
    return im
