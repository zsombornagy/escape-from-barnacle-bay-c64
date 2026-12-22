"""Heads at VIC-II scale. One character in the base is two screen pixels.
The separate black detail sprite uses single pixels. Its origin is the
top left of the base. Strokes are (x, y, length) in screen pixels.
"""
from pathlib import Path

# Room order matches the picture banks. Each entry supplies the pose name,
# origin, color rows, permanent detail, open eye, closed eye and mouth shapes.
faces = {
    'dock': [
        ('pruitt',124,48,[
            '...66666....',
            '...676666...',
            '...6766666..',
            '...6666666..',
            '70000000660.',
            '777aaaaa00..',
            '777aaaaaa0..',
            '77aaaaaaa0..',
            '7aaaaaaaa0..',
            '77aaaaaa0...',
            '77aaaaaa0...',
            '777aaaa00...',
            '7777aa066...',
            '77766a6666..',
        ], [(6,5,4),(11,6,1),(14,7,1),(4,9,6),(5,8,3)],
         [(7,6,2),(7,7,2)],[(6,7,4)],[(5,10,5)],[(5,10,6),(6,11,4)]),
    ],
    'tavern': [
        ('captain',31,48,[
            '...00000....',
            '..0077770...',
            '.07000070...',
            '.000000000..',
            '00000000000.',
            '00077777770.',
            '..000aaaa0..',
            '...00aaaaa..',
            '...0aaaaaa..',
            '...0aaaaaa..',
            '..000aaaaaa.',
            '...00aaaaa..',
            '...000777a..',
            '...0000000..',
            '..22000000..',
            '.22220000...',
        ], [(9,7,2),(11,8,2),(12,9,2),(13,10,4),(11,11,4),(17,11,3),(16,7,3)],
         [(17,8,2),(18,9,1)],[(16,9,4)],[(13,12,1)],[(12,12,6)]),
        ('molly',126,42,[
            '.......0880.',
            '...08888880.',
            '..088888880.',
            '..88888880..',
            '..aaaa88800.',
            '..aaaaa800..',
            '..aaaaaa0...',
            '.aaaaaaa0...',
            'aaaaaaaa0...',
            '.aaaaaa0....',
            '..aaaaa0....',
            '..aaaaa.....',
            '....aa......',
            '...5aa5.....',
        ], [(4,5,4),(9,4,2),(11,5,2),(12,6,1),(12,8,1),(13,9,1),(15,3,2)],
         [(5,6,2),(5,7,2)],[(4,7,4)],[(3,9,4),(7,8,1)],[(3,9,5),(4,10,3)]),
    ],
    'shop': [
        ('quibble',107,47,[
            '...aaaa.....',
            '..aaaaaa....',
            '.aaaaaaaa...',
            '.aaaaaaaa1..',
            '.111aa11111.',
            '.111aa11111.',
            '.111aa11111.',
            'aaaaaaa111..',
            'aaaaaa1a1...',
            '.aaaaaa0....',
            '..aaaaa0....',
            '...aaa04....',
            '....aa044...',
            '....1a0444..',
        ], [(2,3,5),(9,3,4),(1,4,2),(6,4,1),(1,5,2),(6,5,1),(1,6,2),(6,6,1),
            (3,7,3),(7,5,2),(9,4,1),(13,4,1),(9,5,1),(13,5,4),(9,6,1),(13,6,1),
            (10,7,3),(2,8,6),(12,8,1)],
         [(4,5,1),(4,6,1),(11,5,1),(11,6,1)],[(3,6,3),(10,6,3)],
         [(4,10,4)],[(4,9,4),(4,10,5)]),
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
        ], [(4,4,4),(2,5,2),(12,6,1),(13,7,1),(3,8,3),(9,9,1),(8,10,1),(6,12,1)],
         [(4,5,2),(4,6,2)],[(3,6,4)],[(3,10,4)],[(2,10,6),(3,11,4)]),
    ],
}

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
