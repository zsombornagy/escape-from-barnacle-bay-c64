"""Decode bitmap and sprite graphics from the Ocean cartridge."""
from pathlib import Path
from PIL import Image

cart = Path('barnacle.crt').read_bytes()
pal = [bytes.fromhex(c) for c in (
    '000000 ffffff af3c58 7ef3d6 aa40f5 62d532 2c3dec ffff46 '
    'b7631e 775300 ee7b95 626262 949494 b7ff86 7385ff cdcdcd').split()]
pal = [tuple(c) for c in pal]

def bank(n):
    start=64+n*8208+16
    return cart[start:start+8192]

def room(data):
    im=Image.new('RGB',(320,120))
    for cell in range(600):
        c=data[4800+cell]
        inks=[0,c>>4,c&15,data[5400+cell]]
        for y,b in enumerate(data[cell*8:cell*8+8]):
            for x in range(8):
                ink=inks[(b>>(6-2*(x//2)))&3]
                im.putpixel((8*(cell%40)+x,8*(cell//40)+y),pal[ink])
    return im

def hero(frame,detail,changes=()):
    im=Image.new('RGBA',(24,42))
    start=frame*256+(0 if detail else 128)
    pattern=bytearray(bank(9)[start:start+128])
    for offset,mask in changes:
        pattern[offset]^=mask
    for y in range(42):
        row=y//21*64+y%21*3
        for x in range(24):
            b=pattern[row+x//8]
            if detail:
                ink=(b>>(7-x%8))&1
            else:
                code=(b>>(6-2*((x%8)//2)))&3
                ink=[None,0,6 if y<21 else 9,10][code]
                if ink is None: continue
            if detail and not ink: continue
            im.putpixel((x,y),pal[ink]+(255,))
    return im
