"""Heads at VIC-II scale. One character in the base is two screen pixels.
The separate black detail sprite uses single pixels. Its origin is the
top left of the base. Strokes are (x, y, length) in screen pixels.
"""
from pathlib import Path

def profile(art):
    """Split dot-scale artwork into paired bitmap inks and black sprite dots."""
    rows, detail = [], []
    for y, line in enumerate(art.strip().splitlines()):
        pairs = line.split()
        assert len(pairs) == 12
        row = ''
        for x, pair in enumerate(pairs):
            a,b = pair
            if a == b:
                row += a
            else:
                # The foreground sprite can mask either half with black.
                assert '0' in pair, pair
                row += b if a == '0' else a
                detail.append((2*x + pair.index('0'), y, 1))
        rows.append(row)
    return rows, detail

# Room order matches the picture banks. Each entry supplies the pose name,
# origin, color rows, permanent detail, open eye, closed eye and mouth shapes.
faces = {
    'dock': [
        ('pruitt',124,48,[
            '....66......',
            '...6766.....',
            '...6a666....',
            '...666666...',
            '..06666666..',
            '700000066677',
            '777aaaa00777',
            '777aaaaa0777',
            '77aaaaa00777',
            '77aaaaa00777',
            '77aaaaaa0777',
            '777aaaa00777',
            '777aaaa66677',
            '77766a666677',
        ], [(6,3,1),(8,3,1),(12,4,1),(12,5,2),(11,6,2),(13,7,2),(13,8,1),
            (4,10,6),(13,9,1)],
         [(7,7,2),(8,8,1)],[(6,8,3)],[(7,11,1)],[(6,11,4),(7,12,2)]),
    ],
    'tavern': [
        ('captain',31,48,*profile("""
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
            .. .. .. .. .0 00 08 00 80 00 80 00
            .. .. .. .. .. 00 88 90 00 aa aa 00
            .. .. .. .. .0 02 22 aa 00 0a 00 00
            .. .. .. 22 22 22 22 aa a0 00 00 0.
        """), [(17,10,3),(17,11,2)],[(16,11,4)],[(20,15,1)],[(19,15,3),(19,16,1)]),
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
            .. .. .. 99 aa 99 99 .. .. .. .. ..
            .. .. .. .. 0a aa a0 0. .. .. .. ..
        """), [(7,7,2),(7,8,1)],[(6,8,3)],[(6,11,2)],[(6,11,3),(7,12,2)]),
    ],
    'shop': [
        ('quibble',107,47,*profile("""
            .. .. .. .. aa aa aa .. .. .. .. ..
            .. .. .. aa aa aa aa .. .. .. .. ..
            .. .. .. ff aa aa aa cc ff .. .. ..
            .. .. .0 aa aa aa ff ff ff .. .. ..
            .. .. f0 00 ff 00 cc cc ff .. .. ..
            .. .. .. aa 00 aa ff aa ff cc .. ..
            .. .. aa aa aa aa cc aa cc .. .. ..
            .. .. .0 ff aa aa aa .0 .. .. .. ..
            .. .. .. ff ff aa aa .. .. .. .. ..
            .. .. .. aa aa aa 00 11 .. .. .. ..
            .. .. .. .0 aa 00 aa 44 00 .. .. ..
            .. .. .. .. 11 aa 04 44 44 .. .. ..
            .. .. .. .. 11 aa 04 44 44 11 .. ..
            .. .. .. .. 11 aa 04 44 44 11 .. ..
        """), [(7,3,1),(10,3,1)],[(6,3,2),(9,3,2)],[(6,9,1)],[(6,9,3),(8,10,1)]),
    ],
    'jungle': [
        ('barnaby',84,52,[
            '....1111....',
            '..1111111...',
            '..aaaa111...',
            '.aaaaaa111..',
            '.111aaa111..',
            '.aaaa1aa11..',
            '.aaaa1aa11..',
            'aaaaa1a118..',
            'aaa1111188..',
            '.11111188...',
            '.11111888...',
            '.11118a888..',
            '.111008888..',
            '..11008888..',
            '..1.........',
        ], [(4,3,4),(2,5,1),(12,6,1),(13,7,1),(3,8,3),(9,9,1)],
         [(4,5,2),(4,6,2)],[(3,6,4)],[(3,10,3)],[(3,10,5),(4,11,3)]),
    ],
}

def chef_mouth(left=False):
    # Two double pixels change from pink (11) to black (01).
    for x,y in [(12,13),(14,14)]:
        if left:
            x=22-x
        yield y*3+x//8, 128>>(x%8)

def draw_heads(layer,room):
    for _,x,y,rows,*_ in faces.get(room,[]):
        for j,row in enumerate(rows):
            assert len(row)==12
            layer[y+j,x:x+12]=[-1 if c=='.' else int(c,16) for c in row]

def plane(strokes):
    data=bytearray(64)
    for x,y,w in strokes:
        assert 0<=x<x+w<=24 and 0<=y<21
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
