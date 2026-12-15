"""Reassemble the web walk cycle, then layer high-res white over multicolor."""
from PIL import Image, ImageOps
from pathlib import Path
import re, json

web=Path('_inbox/escape-from-barnacle-bay')
def sprite(name):
    return Image.open(web/f'art/sprites/fennimore{name}.png').convert('RGBA')

poses=[]
for frame in range(7):
    im=Image.new('RGBA',(27,59))
    if not frame:
        im.alpha_composite(sprite(''),(4,0))
    else:
        x=(frame-1)*27
        im.alpha_composite(sprite('-legs').crop((x,0,x+27,23)),(0,36))
        im.alpha_composite(sprite('-walk').crop((x,0,x+27,47)),(0,int(frame in (1,4))))
    poses.append(im.resize((24,42),Image.Resampling.NEAREST))

def ink(p):
    r,g,b,a=p
    if not a: return 0
    if min(r,g,b)>150: return 4
    if b>r+40: return 2
    if r>=145: return 3
    return 1

def encode(im):
    pixels=list(map(ink,im.get_flattened_data() if hasattr(im,'get_flattened_data') else im.getdata()))
    white,base=bytearray(),bytearray()
    for i in range(0,len(pixels),8):
        row=pixels[i:i+8]
        white.append(sum((c==4)<<(7-j) for j,c in enumerate(row)))
        base.append(sum(max((c for c in row[j:j+2] if c!=4),default=0)<<(6-j)
                        for j in range(0,8,2)))
    return b''.join(plane[i:i+63]+b'\0' for plane in (white,base) for i in (0,63))

Path('data/hero.bin').write_bytes(b''.join(encode(im) for im in poses+list(map(ImageOps.mirror,poses))))

# One custom character per pocket icon, preserving the original silhouettes.
source=(web/'js/game/items.js').read_text()
icons=bytearray()
for item in 'stick coconut bottle cork note rod boot coin form sform biscuit key oars compass'.split():
    body=source.split("defineItem('"+item+"'")[1].split('icon:')[1].split(']]')[0]+']]'
    im=Image.new('L',(14,14))
    for x,y,w,h,color in json.loads(body.replace("'",'"')):
        im.paste(255,(x,y,x+w,y+h))
    icons+=im.resize((8,8),Image.Resampling.BOX).point(lambda p:255 if p>85 else 0).convert('1').tobytes()
Path('data/icons.bin').write_bytes(icons)
