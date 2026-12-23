"""Alternative portraits for the face viewer. Each group spans two screen dots."""
from PIL import Image
from art_decode import pal
from faces import profile, plane

# The chef can overlay a white dot on either half of a sprite pixel.
chef = """
    .. .. .. .. 11 11 1. .. .. .. .. ..
    .. .. .1 11 11 11 11 .1 11 .. .. ..
    .. .. 11 11 11 11 11 11 11 1. .. ..
    .. .1 11 11 11 11 11 11 11 11 .. ..
    .. .1 11 11 11 11 11 11 11 10 .. ..
    .. .. 11 11 01 11 11 10 11 00 .. ..
    .. .. .. 00 01 11 11 10 00 .. .. ..
    .. .. .. .. 01 11 11 11 11 .. .. ..
    .. .. .. .. 00 00 00 00 00 .. .. ..
    .. .. .. .. 00 00 aa aa aa .. .. ..
    .. .. .. .. 00 aa aa 10 aa .. .. ..
    .. .. .. .. 00 aa aa 10 aa .. .. ..
    .. .. .. .. 00 00 aa aa aa aa .. ..
    .. .. .. .. 00 00 aa aa aa .. .. ..
    .. .. .. .. .. 00 aa aa 00 .. .. ..
    .. .. .. .. .. 00 aa aa aa .. .. ..
    .. .. .. .. .. .. aa aa .. .. .. ..
"""

# Pruitt uses a multicolor background with a single black detail sprite.
uniform, trim = profile("""
    .. .. .. .. .. 66 66 66 .. .. .. ..
    .. .. .. 66 66 66 66 66 66 .. .. ..
    .. .. .. 66 77 66 66 66 66 66 .. ..
    .. .. .. 66 77 66 66 66 66 66 60 ..
    .. .. .. 00 00 77 77 77 60 00 0. ..
    .. .0 00 00 aa aa aa 00 66 00 .. ..
    .. .. .. aa aa aa aa aa 00 .. .. ..
    .. .. .. aa aa aa aa aa a0 .. .. ..
    .. .. aa aa aa aa aa aa 00 .. .. ..
    .. .. .. aa aa aa aa 00 00 .. .. ..
    .. .. .0 00 00 0a aa aa 00 .. .. ..
    .. .. .. aa aa aa aa aa 66 66 .. ..
    .. .. .. aa aa aa aa 66 66 66 66 ..
    .. .. .. aa aa aa aa 66 66 66 66 ..
    .. .. .. .. aa aa 66 66 66 66 66 ..
""")

def trial_chef(pose):
    pic = Image.new('RGBA',(24,17))
    for y,line in enumerate(chef.strip().splitlines()):
        pairs = line.split()
        assert len(pairs)==12
        for x,pair in enumerate(pairs):
            assert len(set(pair)-{'1'})<=1
            for i,ink in enumerate(pair):
                if ink!='.':
                    pic.putpixel((2*x+i,y),pal[int(ink,16)])
    if pose==2:
        for x,y in [(14,14),(16,15)]:
            for i in [x,x+1]:
                pic.putpixel((i,y),pal[0])
    return pic.crop(pic.getbbox())

def trial_pruitt(pose):
    pic=Image.new('RGBA',(24,21))
    for y,row in enumerate(uniform):
        for x,ink in enumerate(row):
            if ink!='.':
                for i in [2*x,2*x+1]:
                    pic.putpixel((i,y),pal[int(ink,16)])
    eyes = [(7,7,3)] if pose==3 else [(8,6,2),(8,7,1)]
    lips = [(6,12,3),(6,13,2)] if pose==2 else [(6,12,2)]
    mask = plane(trim+eyes+lips+[(14,6,2),(7,9,3),(11,11,1)])
    pic.paste(pal[0]+(255,), (0,0,24,21), Image.frombytes('1',(24,21),bytes(mask[:63])))
    return pic.crop((0,0,24,len(uniform)))
