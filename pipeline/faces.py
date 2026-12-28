"""Heads at VIC-II scale. One character in the base is two screen pixels.
The separate black detail sprite uses single pixels. Its origin is the
top left of the base. Strokes are (x, y, length) in screen pixels.
"""
from pathlib import Path
from pipeline.contracts import require

def profile(art):
    """Split dot-scale artwork into paired bitmap inks and black sprite dots."""
    rows, detail = [], []
    for y, line in enumerate(art.strip().splitlines()):
        pairs = line.split()
        require(len(pairs) == 12, f"faces.py: expected 12 pairs, got {pairs}")
        row = ''
        for x, pair in enumerate(pairs):
            a,b = pair
            if a == b:
                row += a
            else:
                # The foreground sprite can mask either half with black.
                require('0' in pair, f"faces.py: expected transparent pixel in {pair}")
                row += b if a == '0' else a
                detail.append((2*x + pair.index('0'), y, 1))
        rows.append(row)
    return rows, detail

# Hardtack F uses the lower three sprite rows over the collar.
full_beard = [(12,14,5),(12,15,6),(13,16,5),(14,17,5),(21,17,2),(15,18,8),(17,19,5),(18,20,2)]

def captain_profile(art):
    rows,detail = profile(art)
    return rows,detail+full_beard

# Room order matches the picture banks. Each entry supplies the pose name,
# origin, color rows, permanent detail, open eye, closed eye and mouth shapes.
faces = {
    'dock': [
        ('pruitt',124,48,*profile("""
            .. .. .. .. 66 60 .. .. .. .. .. ..
            .. .. .. 66 77 66 60 .. .. .. .. ..
            .. .. .. 66 77 66 66 60 .. .. .. ..
            .. .. .. 66 66 00 66 66 60 .. .. ..
            .. .. 66 66 66 66 00 66 66 60 .. ..
            77 70 00 00 00 aa a0 00 66 60 77 77
            77 77 77 aa aa aa aa 00 00 00 77 77
            77 77 77 aa aa aa aa 0a a0 77 77 77
            77 77 aa aa aa aa aa aa 00 77 77 77
            77 77 00 00 00 aa aa a0 00 77 77 77
            77 70 00 00 00 0a aa 00 00 77 77 77
            77 77 77 aa aa aa aa aa 66 77 77 77
            77 77 77 aa aa aa aa 66 66 66 77 77
            77 77 77 aa aa aa 66 66 66 66 77 77
            77 77 77 aa aa 66 66 66 66 66 77 77
            77 77 66 66 66 66 66 77 66 66 77 77
        """), [(8,6,2),(9,7,1)],[(7,7,3)],[(6,12,2)],[(6,12,3),(6,13,2)]),
    ],
    'tavern': [
        ('captain',31,48,*captain_profile("""
            .. .. 22 22 0. .. .. .. .. .. .. ..
            .0 22 22 22 22 .. .. .0 88 88 .. ..
            22 22 22 22 22 22 .. 88 00 00 88 ..
            20 .0 .0 22 22 22 08 00 07 77 08 ..
            .. .. .. .. 02 00 00 00 07 77 00 88
            .. .. .. .. .0 08 00 00 00 70 00 08
            .. .. .. .. 08 00 00 00 00 00 00 00
            .. .. .. 88 80 00 00 00 00 00 00 00
            .. .. .. 80 00 00 00 09 08 88 80 00
            .. .. .. 00 00 00 00 08 99 88 80 00
            .. .. .. .. 00 00 80 08 aa aa a0 ..
            .. .. .. .. .. 00 aa 0a aa 88 aa ..
            .. .. .. .. .. 00 88 08 aa aa aa 0.
            .. .. .. .. .0 00 00 00 aa 00 00 0.
            .. .. .. .. .0 00 08 00 80 aa aa 00
            .. .. .. .. .. 00 88 90 00 aa aa 00
            .. .. .. .. .0 02 22 aa 00 aa aa 00
            .. .. .. 22 22 22 22 aa a0 aa a0 0.
        """), [(17,10,3),(17,11,2)],[(16,11,4)],[(19,15,2)],[(19,15,2),(19,16,2)]),
        ('molly',126,42,*profile("""
            .. .. .. .. .. .. .. 99 90 .. .. ..
            .. .. .. .. .. .. .0 99 99 99 .. ..
            .. .. .. .. .0 00 .0 09 00 99 .. ..
            .. .. .. 00 99 99 90 00 99 09 .. ..
            .. .. 99 09 99 99 90 00 09 09 .. ..
            .. .. .. aa aa 09 99 00 09 90 .. ..
            .. .. .. aa aa 99 99 90 00 00 .. ..
            .. .. .. aa aa a0 09 00 00 0. .. ..
            .. .. .. aa aa aa aa 00 00 0. .. ..
            .. .. aa aa aa aa aa 00 .0 0. .. ..
            .. .. .. aa aa aa a0 00 .. .. .. ..
            .. .. .. aa aa aa a0 00 .. .. .. ..
            .. .. .. aa aa aa 00 .. .. .. .. ..
            .. .. .. aa aa 99 99 .. .. .. .. ..
            .. .. .. .. 0a aa a0 0. .. .. .. ..
        """), [(7,7,2),(7,8,1)],[(6,8,3)],[(6,11,2)],[(6,11,3),(6,12,2)]),
    ],
    'shop': [
        ('quibble',107,47,*profile("""
            .. .. .. .. aa aa .. .. .. .. .. ..
            .. .. .. aa aa aa aa .. .. .. .. ..
            .. .. .. aa aa aa ff ff ff .. .. ..
            .. .. .. aa aa aa aa ff cc .. .. ..
            .. .. 0f f0 00 00 00 00 ff .. .. ..
            .. .. 0f f0 aa aa ff aa ff .. .. ..
            .. .. aa aa aa aa cc aa cc .. .. ..
            .. .. .. ff ff aa aa 00 .. .. .. ..
            .. .. .. ff ff aa aa .. .. .. .. ..
            .. .. .. aa aa aa 00 11 .. .. .. ..
            .. .. .. aa aa 00 aa 44 00 .. .. ..
            .. .. .. aa aa aa 04 44 44 .. .. ..
            .. .. .. .. 11 aa 04 44 44 11 .. ..
            .. .. .. .. 11 aa 04 44 44 11 .. ..
        """), [(7,3,2)],[(6,3,3)],[(6,9,2)],[(6,9,3),(6,10,2)]),
    ],
    'jungle': [
        ('barnaby',84,52,*profile("""
            .. .. .. ff cc cc .. .. .. .. .. ..
            .. .. ff aa ff ff cc .. .. .. .. ..
            .. .. aa aa ff ff ff .. .. .. .. ..
            .. .. aa aa ff cc ff .. .. .. .. ..
            .. .. aa aa aa ff ff cc .. .. .. ..
            .. .. aa aa aa aa ff cc .. .. .. ..
            .. aa aa aa aa aa cc ff .. .. .. ..
            .. .. aa aa ff aa cc ff .. .. .. ..
            .. ff ff ff ff 0c ff cc .. .. .. ..
            .. cc aa aa ff a0 00 cc .. .. .. ..
            .. ff ff ff c0 aa 00 00 99 .. .. ..
            .. ff cc ff cc aa a0 00 99 .. .. ..
            ff ff ff cc .. 0a aa 99 99 0. .. ..
            ff ff cc .. .0 0a 09 99 99 90 .. ..
            ff cc .. .. 00 0a 99 90 99 99 .. ..
            cc .. .. .. .0 90 99 90 09 99 0. ..
            .. .. .. .. .. 99 99 90 00 90 88 ..
            .. .. .. .. .. 09 99 99 00 08 aa ..
        """), [(5,4,2),(6,5,1)],[(5,5,3)],[(4,9,2)],[(3,9,4),(4,10,2)]),
    ],
}

def chef_mouth(left=False):
    # Open one double-width pixel under the lip, preserving the chin.
    x=6 if left else 16
    yield 17*3+x//8, 128>>(x%8)

def draw_heads(layer,room):
    for _,x,y,rows,*_ in faces.get(room,[]):
        for j,row in enumerate(rows):
            require(len(row)==12, f"faces.py: expected 12 pixels in {row}")
            layer[y+j,x:x+12]=[-1 if c=='.' else int(c,16) for c in row]

def plane(strokes):
    data=bytearray(64)
    for x,y,w in strokes:
        require(0<=x<x+w<=24 and 0<=y<21, f"faces.py: stroke x={x}, y={y}, width={w} outside 24x21")
        for u in range(x,x+w):
            data[y*3+u//8] |= 128>>(u%8)
    return data

def generate():
    blocks=[]
    registers=[]
    for room in ('beach','dock','tavern','shop','jungle'):
        block=bytearray()
        coords=[0]*4
        enable=hi=0
        for name,x,y,rows,detail,eye,blink,lips,talk in faces.get(room,[]):
            slot=len(block)//64
            coords[slot*2:slot*2+2]=[(24+2*x)&255,50+y]
            enable |= 64<<slot
            if 24+2*x>=256: hi |= 64<<slot
            block.extend(plane(detail+eye+lips))
        registers.append([enable,hi,*coords])
        blocks.append(block.ljust(128,b'\0'))
    Path('data/faces.bin').write_bytes(b''.join(blocks))

    registers.append([0]*6)  # island
    Path('data/faces.h').write_text('static const u8 faceRegs[][6]={\n'+
        ''.join('    {'+','.join(map(str,row))+'},\n' for row in registers)+'};\n')

if __name__=='__main__':
    generate()
