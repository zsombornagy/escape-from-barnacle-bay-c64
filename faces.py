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
            (6,9,2),(4,10,6),(13,9,1)],
         [(7,7,2),(7,8,1)],[(6,8,3)],[(7,11,1)],[(6,11,4),(7,12,2)]),
    ],
    'tavern': [
        ('captain',31,48,[
            '..22........',
            '.2222..0770.',
            '222222070070',
            '2..220000770',
            '....00000770',
            '....70000000',
            '...700000000',
            '..0000000000',
            '.00000088800',
            '...000008800',
            '....008aaaa.',
            '.....0a8aaa.',
            '.....08aaaa.',
            '....0000a00.',
            '....008aaa0.',
            '...22008880.',
            '..22200000..',
        ], [(1,3,1),(5,2,1),(8,3,1),(15,2,1),(18,4,1),(16,8,1),(20,8,1),
            (13,10,1),(14,11,1),(15,12,1),(19,12,1),(14,14,1)],
         [(18,10,2),(18,11,1)],[(17,11,3)],[(16,14,2)],[(15,14,4),(16,15,3)]),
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
        ], [(4,4,4),(9,4,2),(11,5,2),(12,6,1),(12,8,1),(13,9,1),(15,3,2)],
         [(5,6,2),(5,7,2)],[(4,7,4)],[(4,10,3),(7,9,1)],[(4,9,4),(4,10,4)]),
    ],
    'shop': [
        ('quibble',107,47,[
            '....aaa.....',
            '...aaaaa....',
            '..aaaaaaa...',
            '..faafaaaf..',
            '.0fffffffff.',
            '.0fffffffff.',
            '..affffaaaf.',
            '.aaaaaafa...',
            '.fffaaa0....',
            '..ffaaa0....',
            '..aaaaa04...',
            '...aa0044...',
            '....aa044...',
            '....1a0444..',
        ], [(3,4,1),(7,4,2),(12,4,3),(3,5,1),(7,5,2),(12,5,1),(4,6,3),(9,6,3),
            (3,8,1),(6,9,1),(10,10,1)],
         [(5,4,1),(5,5,1),(10,4,1),(10,5,1)],[(4,5,3),(9,5,3)],[(4,10,2)],[(4,10,4),(6,11,2)]),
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
