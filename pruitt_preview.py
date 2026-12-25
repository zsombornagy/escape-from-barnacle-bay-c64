"""Render alternate dock portraits without changing the cartridge."""
from PIL import Image
from art_decode import pal
from faces import faces, profile

_, _, _, original, _, _, _, lips, talk = faces['dock'][0]
# Same 24-dot canvas, window and collar as the dock bitmap.
caps = ["""
.. .. .. .. 66 66 66 66 .. .. .. ..
.. .. 66 66 66 66 66 66 66 .. .. ..
.. .. 66 66 77 66 66 66 66 66 .. ..
.. .. .. 66 77 66 66 66 66 60 .. ..
.. .. .. 77 77 77 77 00 00 00 .. ..
77 70 00 00 00 aa aa 00 66 00 77 77
77 77 77 aa aa aa aa 00 00 77 77 77
77 77 77 aa aa aa aa aa a0 77 77 77
77 77 aa aa aa aa aa aa 00 77 77 77
77 77 77 a0 00 0a aa 00 00 77 77 77
77 77 70 00 00 00 0a aa 00 77 77 77
77 77 77 aa aa aa 0a aa 66 66 77 77
""","""
.. .. .. .. .. .. 66 66 66 .. .. ..
.. .. .. .. 66 66 66 66 66 66 .. ..
.. .. .. 66 66 77 66 66 66 66 60 ..
.. .. .. 66 77 77 66 66 66 66 60 ..
.. .. .. 00 00 77 77 77 77 00 00 ..
77 77 00 00 aa aa aa aa 00 00 77 77
77 77 77 aa aa aa aa 00 00 77 77 77
77 77 77 aa aa aa aa aa 00 77 77 77
77 77 aa aa aa aa aa aa a0 77 77 77
77 77 77 aa 00 aa aa a0 00 77 77 77
77 77 77 00 00 00 aa aa 00 77 77 77
77 77 77 aa aa aa aa aa 66 66 77 77
"""]
eyes = [[(8,6,3),(9,7,1)], [(8,6,1),(8,7,1)]]
sheet = Image.new('RGBA',(96,72))
sheet.paste(Image.open('site/portraits.png').crop((32,24,128,48)))
for n,cap in enumerate(caps,1):
    rows,detail = profile(cap)
    rows += original[len(rows):]
    for col,(eye,mouth) in enumerate([(eyes[n-1],lips),(eyes[n-1],talk),([(7,7,3)],lips)]):
        im = Image.new('RGBA',(24,16))
        for y,row in enumerate(rows):
            for x,c in enumerate(row):
                if c == '.' or (5<=y<14 and c=='7'): continue
                im.paste(pal[int(c,16)]+(255,), (2*x,y,2*x+2,y+1))
        for x,y,w in detail+eye+mouth:
            im.paste(pal[0]+(255,), (x,y,x+w,y+1))
        im = im.crop(im.getbbox())
        sheet.paste(im,(32*col+(32-im.width)//2,n*24+4))
sheet.save('site/pruitt.png')
