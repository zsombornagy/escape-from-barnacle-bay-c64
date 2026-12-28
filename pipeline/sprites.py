"""Reassemble the web walk cycle, then layer high-res white over multicolor."""
from pipeline.contracts import require
from PIL import Image, ImageOps
from pathlib import Path
import json

content=Path('content')
def sprite(name):
    return Image.open(content/f'sprites/fennimore{name}.png').convert('RGBA')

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

def encode(im,bob,flip,frame):
    pixels=list(map(ink,im.get_flattened_data() if hasattr(im,'get_flattened_data') else im.getdata()))
    white,base=bytearray(),bytearray()
    for i in range(0,len(pixels),8):
        row=pixels[i:i+8]
        white.append(sum((c==4)<<(7-j) for j,c in enumerate(row)))
        base.append(sum(max((c for c in row[j:j+2] if c!=4),default=0)<<(6-j)
                        for j in range(0,8,2)))
    # Repaint the chef's profile at sprite resolution. Walk frames 1
    # and 4 carry the entire head one raster line lower.
    # White dots can cover either half of a multicolor pair.
    profile = """
        .. .. .. .. .. .. 11 11 .. .. .. ..
        .. .. .. .. .. 11 11 11 1. .. .. ..
        .. .. .. 11 11 11 11 11 1. .. .. ..
        .. .. 11 11 11 11 11 11 1. .. .. ..
        .. .. 11 11 11 11 11 11 .. .. .. ..
        .. .. 11 11 11 00 11 11 1. .. .. ..
        .. .. .. 01 00 11 11 11 1. .. .. ..
        .. .. .. .. 01 11 11 11 1. .. .. ..
        .. .. .. .. 01 11 11 11 10 .. .. ..
        .. .. .. .. 01 11 11 00 00 .. .. ..
        .. .. .. .. .. 00 aa aa aa .. .. ..
        .. .. .. .. 00 00 aa aa aa .. .. ..
        .. .. .. .. 00 00 aa 00 aa .. .. ..
        .. .. .. .. 00 00 aa 10 aa .. .. ..
        .. .. .. 00 00 00 aa aa aa aa .. ..
        .. .. .. .. 00 00 aa aa aa .. .. ..
        .. .. .. .. 00 00 aa aa 00 .. .. ..
        .. .. .. .. .. 00 aa aa aa .. .. ..
        .. .. .. .. .. aa aa aa aa .. .. ..
    """
    # Keep the apron straps narrow at the shoulders. The elbows sit
    # outside the bib, so the reach poses can replace the right sleeve.
    jacket = '''
        .. .. .. .. bb 11 aa aa 1b .. .. ..
        .. .. .. bb bb b1 11 11 1b .. .. ..
        .. .. bb bb 00 bb 11 11 bb bb .. ..
        .. .. bb bb 00 bb 11 11 bb bb .. ..
        .. .. aa aa 00 bb 11 11 aa aa .. ..
        .. .. aa aa bb b1 11 11 aa aa .. ..
        .. .. .. aa aa b1 11 11 aa .. .. ..
        .. .. .. aa aa 01 11 11 aa .. .. ..
        .. .. .. .. aa a1 11 11 aa .. .. ..
        .. .. .. .. 00 01 11 11 1. .. .. ..
        .. .. .. .. 00 01 11 11 1. .. .. ..
        .. .. .. .. 00 11 11 11 1. .. .. ..
        .. .. .. .. 00 11 11 11 11 .. .. ..
        .. .. .. .. 00 11 11 11 11 .. .. ..
    '''
    rows=profile.strip().splitlines()
    if frame==0:
        rows.extend(jacket.strip().splitlines())
    else:
        # Keep each swinging arm attached to its sleeve at full extension.
        # The two passing poses share a silhouette on opposite strides.
        arms = {
            1: '...bbbb11b.. ..bbbb111bb. ..bbb0111bb. ..aab0111aa. ..a.b0111.aa .aa.b0111..a .a..b0111...',
            2: '...bbb11b... ...bbb11b... ...aab11b... ...aab11a... ...aab11a... ...aab11a... ....ab11....',
            3: '...bbb11b... ...bbb11b... ....aa11b... ....aa11b... ....baa1a... ....baa1a... ....bb11....',
            4: '...bbb11bb.. ...bbbb11bb. ...bbbbaabb. ...bbbaa1aa. ....bbaa1.a. ....bb1aa.aa ....bb11aa..',
        }
        swing=arms[{5:3,6:2}.get(frame,frame)].split()
        rows.extend(['']*(21-bob-len(rows)))
        for line in swing:
            require(len(line)==12, f"sprites.py: expected 12 pixels in {line}")
            rows.append(''.join(c*2 for c in line))
    for y,line in enumerate(rows):
        if not line: continue
        row=''.join(line.split())
        require(len(row)==24, f"sprites.py: expected 24 pixels in {row}")
        if flip: row=row[::-1]
        i=3*(y+bob)
        codes=[]
        for x in range(0,24,2):
            pair=row[x:x+2].replace('1','')
            require(len(set(pair))<=1, f"sprites.py: expected matching pixels in {pair}")
            codes.append({'':'00','.':'00','0':'01','b':'10','a':'11'}[pair[:1]])
        base[i:i+3]=int(''.join(codes),2).to_bytes(3,'big')
        white[i:i+3]=int(''.join('1' if c=='1' else '0' for c in row),2).to_bytes(3,'big')
    return b''.join(plane[i:i+63]+b'\0' for plane in (white,base) for i in (0,63))

Path('data/hero.bin').write_bytes(b''.join(encode(ImageOps.mirror(im) if flip else im,int(i in (1,4)),flip,i)
    for flip in (False,True) for i,im in enumerate(poses)))

# One custom character per pocket icon, preserving the original silhouettes.
items=json.loads((content/'items.json').read_text())
icons=bytearray()
for item in json.loads((content/'game.json').read_text())['items']:
    im=Image.new('L',(14,14))
    for x,y,w,h,color in items[item]['icon']:
        im.paste(255,(x,y,x+w,y+h))
    icons+=im.resize((8,8),Image.Resampling.BOX).point(lambda p:255 if p>85 else 0).convert('1').tobytes()
Path('data/icons.bin').write_bytes(icons)

# The map uses two slots. Each row has six double-width color pixels and
# twelve single-width detail pixels. The surrounding padding centers the
# figure on the same screen coordinates as the full-size walking sprite.
chef = [
    ('......','...#####....'),
    ('..00..','..########..'),
    ('.0000.','.##########.'),
    ('.0000.','...######...'),
    ('.00a0.','...######...'),
    ('.0a0a.','............'),
    ('.0aaaa','............'),
    ('..aa0.','............'),
    ('.bbab.','......##....'),
    ('.bbbb.','....#####...'),
    ('.abbb.','....#####...'),
    ('.0bbb.','....######..'),
    ('.0000.','....######..'),
]
def map_pose(flip,step):
    white=bytearray(64)
    body=bytearray(64)
    feet=['.0..0.','00..00'] if step else ['..00..','..000.']
    for y,(base,detail) in enumerate(chef+[(f,'.'*12) for f in feet]):
        if flip: base,detail=base[::-1],detail[::-1]
        colors=sum('.0ba'.index(c)<<(16-2*i) for i,c in enumerate(base))
        mask=sum((c=='#')<<(17-i) for i,c in enumerate(detail))
        body[3*y:3*y+3]=colors.to_bytes(3,'big')
        white[3*y:3*y+3]=mask.to_bytes(3,'big')
    return white+body

with Path('data/mapchef.h').open('w') as f:
    f.write('/* Generated by sprites.py */\nstatic const u8 mapChef[4][128]={\n')
    for mirror in (False,True):
        for step in (False,True):
            f.write('    {'+','.join(map(str,map_pose(mirror,step)))+'},\n')
    f.write('};\n')
