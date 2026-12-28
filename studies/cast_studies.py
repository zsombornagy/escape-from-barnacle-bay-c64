"""Alternative profiles for the comparison page. Each pair is two VIC-II dots.
Only changed rows are listed. Expressions are separate black sprite strokes.
"""
from pipeline.faces import profile

def variant(actor, start, art, eye=None, blink=None, lips=None, talk=None):
    name,x,y,base,detail,*poses = actor
    rows,strokes = profile(art)
    end = start+len(rows)
    assert end <= len(base)
    fixed = [s for s in detail if not start <= s[1] < end]
    fixed += [(u,v+start,w) for u,v,w in strokes]
    return (name,x,y,base[:start]+rows+base[end:],fixed,
            *(new or old for new,old in zip((eye,blink,lips,talk),poses)))

def hardtack(a):
    # Reconstruct the earlier A profile for the other studies.
    from pipeline.faces import full_beard
    a=(*a[:4],a[4][:-len(full_beard)],*a[5:])
    yield a
    # B: narrow brow and swept moustache
    yield variant(a,8,"""
    .. .. .. 80 00 00 00 09 88 88 80 00
    .. .. .. 00 00 00 00 08 88 88 88 00
    .. .. .. .. 00 00 88 08 aa aa aa ..
    .. .. .. .. .. 00 aa 0a aa aa aa ..
    .. .. .. .. .. 00 88 0a aa aa aa a0
    .. .. .. .. .0 00 00 00 aa a0 00 00
    .. .. .. .. .0 00 08 00 80 0a aa 00
    .. .. .. .. .. 00 88 90 00 aa aa 00
    """,[(18,10,2),(19,11,1)],[(17,11,4)])
    # C: high feather and curled beard
    yield variant(a,0,"""
    .. 22 22 22 22 20 .. .. .. .. .. ..
    22 22 20 22 22 22 20 .0 88 88 .. ..
    20 20 .. .0 22 22 22 88 00 00 88 ..
    .. .. .. .. .0 22 08 00 07 77 08 ..
    .. .. .. .. .. 02 00 00 07 77 00 88
    .. .. .. .. .. 08 00 00 00 70 00 08
    .. .. .. .. 08 00 00 00 00 00 00 00
    .. .. .. 88 80 00 00 00 00 00 00 00
    .. .. .. 80 00 00 00 09 08 88 80 00
    .. .. .. 00 00 00 00 08 99 88 80 00
    .. .. .. .. 00 00 80 08 aa aa a0 ..
    .. .. .. .. .. 00 aa 0a aa aa aa ..
    .. .. .. .. .. 00 88 0a aa aa aa aa
    .. .. .. .. .. 00 00 00 a0 00 00 00
    .. .. .. .. .0 00 00 00 00 aa aa 00
    .. .. .. .. .0 00 00 00 00 aa aa 00
    .. .. .. .. .0 02 20 00 00 aa aa 00
    .. .. .. 22 22 22 22 00 00 00 00 0.
    """,[(18,10,2),(18,11,2)])
    # D: broader cheek and a pointed nose
    yield variant(a,9,"""
    .. .. .. 00 00 00 00 08 99 88 88 00
    .. .. .. .. 00 00 80 08 00 00 aa ..
    .. .. .. .. .. 00 aa 0a aa aa aa ..
    .. .. .. .. .. 00 88 0a aa aa aa aa
    .. .. .. .. .. 00 00 0a aa aa aa 0.
    .. .. .. .. .. 00 08 00 00 00 00 00
    .. .. .. .. .. 00 88 00 aa aa aa 00
    .. .. .. .. .. 22 22 00 0a aa aa 00
    .. .. .. 22 22 22 22 aa 00 00 00 0.
    """,[(19,11,1),(19,12,1)],[(18,12,3)])

    # E and G: continue the beard over the collar using the last sprite rows.
    for shape in [
        [(15,15,3),(15,16,3),(16,17,3),(21,17,2),(17,18,5)],
        [(13,14,5),(14,15,4),(14,16,4),(15,17,4),(21,17,2),(16,18,7),(16,19,3),(20,19,2)]
    ]:
        name,x,y,base,detail,*poses=a
        yield name,x,y,base,detail+shape,*poses

def molly(a):
    # B: bun with loose curls
    yield variant(a,0,"""
    .. .. .. .. .. .. .. 99 99 90 .. ..
    .. .. .. .. .. .. 09 99 09 99 90 ..
    .. .. .. .. 09 99 00 09 99 09 90 ..
    .. .. .. 99 99 99 99 00 09 99 00 ..
    .. .. .0 99 99 99 99 90 00 09 0. ..
    .. .. .. aa aa 99 99 99 90 00 .. ..
    .. .. .. aa aa aa 99 99 90 00 .. ..
    .. .. .. aa aa aa 09 99 00 0. .. ..
    .. .. .. aa aa aa aa aa 00 .. .. ..
    .. .. aa aa aa aa aa 00 00 .. .. ..
    .. .. .0 aa aa aa aa 00 .. .. .. ..
    """,[(8,7,2),(8,8,1)],[(7,8,3)])
    # C: side fringe and a short upturned mouth
    yield variant(a,3,"""
    .. .. .. 09 99 99 99 00 99 09 .. ..
    .. .. 09 99 99 99 99 00 09 09 .. ..
    .. .. 90 09 99 99 99 90 09 90 .. ..
    .. .. .. aa aa aa 99 99 00 00 .. ..
    .. .. .. aa aa aa 09 90 00 .. .. ..
    .. .. .. aa aa aa aa 00 00 .. .. ..
    .. .. aa aa aa aa aa 00 0. .. .. ..
    .. .. .. aa aa aa a0 00 .. .. .. ..
    .. .. .. aa aa aa a0 00 .. .. .. ..
    .. .. .. aa aa aa 00 .. .. .. .. ..
    .. .. .. .. aa aa 99 .. .. .. .. ..
    """,[(8,7,2),(8,8,1)],[(7,8,3)],[(6,11,2),(8,10,1)],[(6,11,3),(8,10,1),(6,12,2)])
    # D: low knot and more open forehead
    yield variant(a,0,"""
    .. .. .. .. .. .. .. .. .. .. .. ..
    .. .. .. .. .. 99 99 .. 99 90 .. ..
    .. .. .. .. 99 99 99 90 99 99 90 ..
    .. .. .. 99 99 99 99 00 99 09 90 ..
    .. .. .. 99 99 99 99 90 00 09 00 ..
    .. .. .. aa aa aa 99 99 90 00 0. ..
    .. .. .. aa aa aa 09 99 90 0. .. ..
    .. .. .. aa aa aa aa 09 00 .. .. ..
    .. .. aa aa aa aa aa 00 00 .. .. ..
    .. .. .0 aa aa aa aa 00 .. .. .. ..
    .. .. .. aa aa aa a0 00 .. .. .. ..
    .. .. .. aa aa aa 00 .. .. .. .. ..
    .. .. .. aa aa 99 99 .. .. .. .. ..
    """,[(7,6,2),(7,7,1)],[(6,7,3)],[(6,10,2)],[(6,10,3),(6,11,2)])

def quibble(a):
    # B: low spectacles and swept hair
    yield variant(a,0,"""
    .. .. .. .. aa aa aa .. .. .. .. ..
    .. .. .. aa aa aa aa aa .. .. .. ..
    .. .. .. aa aa aa aa ff ff cc .. ..
    .. .. .0 aa aa aa ff ff cc ff .. ..
    .. .. f0 00 ff 00 00 00 ff cc .. ..
    .. .. .. aa 00 aa aa aa ff ff cc ..
    .. .. aa aa aa aa aa cc ff cc .. ..
    .. .. .0 ff aa aa aa 00 .. .. .. ..
    .. .. .. ff ff ff aa .. .. .. .. ..
    """,[(7,3,1),(10,3,1)],[(6,3,2),(9,3,2)])
    # A: previous cartridge design
    yield variant(a,0,"""
    .. .. .. .. aa aa aa .. .. .. .. ..
    .. .. .. aa aa aa aa .. .. .. .. ..
    .. .. .. ff aa aa aa cc ff .. .. ..
    .. .. .0 aa aa aa ff ff ff .. .. ..
    .. .. f0 00 ff 00 cc cc ff .. .. ..
    .. .. .. aa 00 aa ff aa ff cc .. ..
    .. .. aa aa aa aa cc aa cc .. .. ..
    .. .. .0 ff aa aa aa .0 .. .. .. ..
    .. .. .. ff ff aa aa .. .. .. .. ..
    """,[(7,3,1),(10,3,1)],[(6,3,2),(9,3,2)])
    # D: high temples, bushy moustache
    yield variant(a,0,"""
    .. .. .. .. aa aa aa .. .. .. .. ..
    .. .. .. aa aa aa aa aa .. .. .. ..
    .. .. .. aa aa aa aa aa ff .. .. ..
    .. .. .0 aa aa aa aa ff ff cc .. ..
    .. .. ff 00 ff 00 cc ff cc ff .. ..
    .. .. .. aa 00 aa aa ff aa ff .. ..
    .. .. aa aa aa aa aa cc aa cc .. ..
    .. .. ff ff ff aa aa a0 .. .. .. ..
    .. .. f0 ff ff ff aa .. .. .. .. ..
    """,[(7,3,1),(10,3,2)],[(6,3,2),(9,3,2)])

def barnaby(a):
    # B: swept hair and tapering beard
    yield variant(a,0,"""
    .. .. .. ff cc cc .. .. .. .. .. ..
    .. .. ff aa ff ff cc .. .. .. .. ..
    .. .. aa aa ff ff ff .. .. .. .. ..
    .. .. aa aa ff cc ff .. .. .. .. ..
    .. .. aa aa aa ff cc ff cc .. .. ..
    .. .. aa aa aa aa cc ff cc .. .. ..
    .. aa aa aa aa aa ff cc ff .. .. ..
    .. aa aa aa aa aa cc ff ff .. .. ..
    .. ff ff aa ff 0c ff cc .. .. .. ..
    .. cc aa aa ff 0a 00 cc .. .. .. ..
    .. ff ff ff cc aa 00 00 99 .. .. ..
    .. ff ff cc cc aa a0 00 99 .. .. ..
    .. cc ff ff .. 0a aa 99 99 0. .. ..
    .. .. ff cc .0 0a 09 99 99 90 .. ..
    .. .. ff .. 00 0a 99 90 99 99 .. ..
    .. .. cc .. .0 90 99 90 09 99 0. ..
    .. .. ff .. .. 99 99 90 00 90 88 ..
    .. .. .. .. .. 09 99 99 00 08 aa ..
    """,[(6,4,1),(6,5,1)],[(5,5,3)])
    # A: previous cartridge design
    yield variant(a,2,"""
    .. .. aa aa ff ff ff .. .. .. .. ..
    .. .. aa aa ff cc ff .. .. .. .. ..
    .. .. aa aa cc ff ff cc .. .. .. ..
    .. .. aa aa cc aa ff cc .. .. .. ..
    .. aa aa aa aa aa ff ff .. .. .. ..
    .. aa aa aa ff aa cc ff .. .. .. ..
    .. ff ff aa f0 0c ff cc .. .. .. ..
    .. cc aa aa ff a0 00 cc .. .. .. ..
    .. ff ff ff c0 aa 00 00 99 .. .. ..
    .. cc ff ff cc aa a0 00 99 .. .. ..
    .. cc ff ff .. 0a aa 99 99 0. .. ..
    .. ff ff cc .0 0a 09 99 99 90 .. ..
    .. ff cc .. 00 0a 99 90 99 99 .. ..
    .. cc ff .. .0 90 99 90 09 99 0. ..
    .. ff .. .. .. 99 99 90 00 90 88 ..
    .. ff .. .. .. 09 99 99 00 08 aa ..
    """,[(5,4,1),(5,5,1)],[(4,5,3)])
    # D: rounded beard and wider brow
    yield variant(a,0,"""
    .. .. .. ff cc cc .. .. .. .. .. ..
    .. .. ff aa ff ff cc .. .. .. .. ..
    .. .. aa aa ff ff ff .. .. .. .. ..
    .. .. aa aa ff cc ff .. .. .. .. ..
    .. .. aa aa aa ff ff cc .. .. .. ..
    .. .. aa aa ff ff ff .. .. .. .. ..
    .. aa aa aa aa aa cc ff .. .. .. ..
    .. aa aa aa aa aa cc ff .. .. .. ..
    .. ff ff aa ff 0c ff cc .. .. .. ..
    .. cc aa aa ff a0 00 cc .. .. .. ..
    .. ff ff ff c0 aa 00 00 99 .. .. ..
    .. ff ff ff cc aa a0 00 99 .. .. ..
    .. ff cc ff .. 0a aa 99 99 0. .. ..
    .. ff ff cc .0 0a 09 99 99 90 .. ..
    .. .. cc .. 00 0a 99 90 99 99 .. ..
    .. .. .. .. .0 90 99 90 09 99 0. ..
    .. .. .. .. .. 99 99 90 00 90 88 ..
    .. .. .. .. .. 09 99 99 00 08 aa ..
    """,[(6,4,2),(6,5,1)],[(5,5,3)])

# Chef studies use pairs of color pixels behind single white dots.
chef = {
    "B": """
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
    .. .. .. .. .. .. aa aa aa .. .. ..
    """,
    "D": """
    .. .. .. .. .. 11 11 11 .. .. .. ..
    .. .. .. 11 11 11 11 11 11 .. .. ..
    .. .. 11 11 11 11 11 11 11 11 .. ..
    .. .. 11 11 11 11 11 11 11 11 .. ..
    .. .. 11 11 11 11 11 11 11 10 .. ..
    .. .. 01 11 10 11 11 11 11 00 .. ..
    .. .. .. 00 11 11 11 11 11 .. .. ..
    .. .. .. .. 11 11 11 11 11 .. .. ..
    .. .. .. 00 00 00 00 00 00 .. .. ..
    .. .. .. 00 00 aa 00 aa aa .. .. ..
    .. .. .. 00 aa aa aa aa aa .. .. ..
    .. .. .. 00 aa aa 10 aa aa .. .. ..
    .. .. .. 00 00 aa 10 aa aa aa .. ..
    .. .. .. .. 00 aa aa aa aa .. .. ..
    .. .. .. .. 00 aa aa aa 00 .. .. ..
    .. .. .. .. .. aa aa aa aa .. .. ..
    .. .. .. .. .. .. aa aa aa .. .. ..
    """,
    "C": """
    .. .. 11 11 11 11 1. .. .. .. .. ..
    .. .1 11 11 11 11 11 11 11 .. .. ..
    .. 11 11 11 11 11 11 11 11 1. .. ..
    .1 11 11 11 11 11 11 11 11 11 .. ..
    .1 11 11 11 11 10 00 11 11 10 .. ..
    .. 11 11 10 01 11 11 11 11 00 .. ..
    .. .. 00 00 11 11 11 11 11 .. .. ..
    .. .. .. 00 11 11 11 11 11 .. .. ..
    .. .. .. .. 00 00 00 00 00 .. .. ..
    .. .. .. .. 00 00 aa aa aa .. .. ..
    .. .. .. .. 00 aa aa 10 aa .. .. ..
    .. .. .. 00 00 aa aa 10 aa .. .. ..
    .. .. 00 00 00 00 aa aa aa aa .. ..
    .. .. .. 00 00 00 aa aa aa .. .. ..
    .. .. .. .. 00 00 aa aa 00 .. .. ..
    .. .. .. .. .. 00 aa aa aa .. .. ..
    .. .. .. .. .. .. aa aa aa .. .. ..
    """,
    # F: tilted hat and a long nose
    "F": """
    .. .. .. 11 11 11 1. .. .. .. .. ..
    .. .. 11 11 11 11 11 11 .. .. .. ..
    .. 11 11 11 11 11 11 11 11 .. .. ..
    .1 11 11 11 11 11 11 11 11 1. .. ..
    .1 11 11 11 11 11 11 11 11 10 .. ..
    .. 01 11 11 10 00 11 11 11 00 .. ..
    .. .. 00 10 11 11 11 11 11 .. .. ..
    .. .. .. 00 11 11 11 11 11 .. .. ..
    .. .. .. .. 01 11 11 11 11 .. .. ..
    .. .. .. .. 00 00 00 00 00 .. .. ..
    .. .. .. .. 00 00 aa aa aa .. .. ..
    .. .. .. 00 00 aa aa 10 aa .. .. ..
    .. .. 00 00 00 aa aa 10 aa .. .. ..
    .. .. .. 00 00 00 aa aa aa aa aa ..
    .. .. .. .. 00 00 aa aa 00 .. .. ..
    .. .. .. .. 00 00 aa aa aa .. .. ..
    .. .. .. .. .. .. aa aa aa .. .. ..
    """,
    # G: narrow brim with a curl over the ear
    "G": """
    .. .. .. .. 11 11 11 11 .. .. .. ..
    .. .. .. 11 11 11 11 11 11 .. .. ..
    .. .. 11 11 11 11 11 11 11 11 .. ..
    .. .. 11 11 11 11 11 11 11 11 .. ..
    .. .. 01 11 11 11 11 11 11 10 .. ..
    .. .. .. 01 11 10 11 10 11 00 .. ..
    .. .. .. 00 01 11 11 11 10 .. .. ..
    .. .. .. .. 01 11 11 11 11 .. .. ..
    .. .. .. .. 00 00 00 00 00 .. .. ..
    .. .. .. 00 00 00 00 aa aa .. .. ..
    .. .. .. 00 00 00 aa aa 10 .. .. ..
    .. .. .. .. 00 aa aa aa 10 .. .. ..
    .. .. .. 00 00 aa aa aa aa aa .. ..
    .. .. .. 00 00 00 aa aa aa .. .. ..
    .. .. .. .. 00 00 aa aa 00 .. .. ..
    .. .. .. .. .. 00 aa aa aa .. .. ..
    .. .. .. .. .. .. aa aa aa .. .. ..
    """
}

# H–J: the web sprite's tucked-in brim, dark eye and smaller chin.
chef.update({
    "H": """
    .. .. .. .. .. 11 11 1. .. .. .. ..
    .. .. .. .. 11 11 11 11 .. .. .. ..
    .. .. .. 11 11 11 11 11 .. .. .. ..
    .. .. .1 11 11 11 11 11 .. .. .. ..
    .. .. 11 11 11 10 01 10 .. .. .. ..
    .. .. 01 11 00 01 11 11 .. .. .. ..
    .. .. 00 10 01 11 11 11 .. .. .. ..
    .. .. .. .. 00 11 11 11 00 .. .. ..
    .. .. .. .. 01 11 11 11 00 .. .. ..
    .. .. .. .. 00 00 00 aa aa .. .. ..
    .. .. .. .. 00 aa aa aa aa .. .. ..
    .. .. .. .. 00 aa aa 00 aa .. .. ..
    .. .. .. 00 00 00 aa aa aa aa .. ..
    .. .. .. 00 00 00 aa aa aa .. .. ..
    .. .. .. .. 00 00 aa aa 00 .. .. ..
    .. .. .. .. .. 00 aa aa aa .. .. ..
    .. .. .. .. .. .. aa aa aa .. .. ..
    """,
    "I": """
    .. .. .. .. .. .. 11 11 .. .. .. ..
    .. .. .. .. .1 11 11 11 1. .. .. ..
    .. .. .. .1 11 11 11 11 1. .. .. ..
    .. .. .1 11 11 11 11 11 1. .. .. ..
    .. .. 11 11 11 11 11 11 10 .. .. ..
    .. .. 01 11 11 00 01 11 10 .. .. ..
    .. .. 00 11 00 01 11 11 10 .. .. ..
    .. .. .. 00 01 11 11 11 00 .. .. ..
    .. .. .. .. 01 11 11 10 00 .. .. ..
    .. .. .. .. 00 00 00 aa aa .. .. ..
    .. .. .. .. 00 00 aa aa aa .. .. ..
    .. .. .. .. 00 aa aa 10 aa .. .. ..
    .. .. .. 00 00 aa aa aa aa aa .. ..
    .. .. 00 00 00 00 aa aa aa .. .. ..
    .. .. .. 00 00 00 aa aa 00 .. .. ..
    .. .. .. .. 00 00 aa aa aa .. .. ..
    .. .. .. .. .. .. aa aa aa .. .. ..
    """,
    "J": """
    .. .. .. .. .. .. 11 11 .. .. .. ..
    .. .. .. .. .. 11 11 11 .. .. .. ..
    .. .. .. .. 11 11 11 11 .. .. .. ..
    .. .. .. 11 11 11 11 11 .. .. .. ..
    .. .. .1 11 11 11 11 10 .. .. .. ..
    .. .. .1 11 11 10 01 11 .. .. .. ..
    .. .. .1 11 10 01 11 11 .. .. .. ..
    .. .. .. 00 00 11 11 11 00 .. .. ..
    .. .. .. .. 00 11 11 11 00 .. .. ..
    .. .. .. .. 00 11 11 00 00 .. .. ..
    .. .. .. .. 00 00 aa aa aa .. .. ..
    .. .. .. .. 00 00 aa 00 aa .. .. ..
    .. .. .. .. 00 aa aa aa aa aa .. ..
    .. .. .. 00 00 00 aa aa aa .. .. ..
    .. .. .. .. 00 00 aa aa 00 .. .. ..
    .. .. .. .. .. 00 aa aa aa .. .. ..
    .. .. .. .. .. .. aa aa aa .. .. ..
    """
})

# A compact toque leaves space for a taller face. All three profiles
# use the earlier two-pixel mouth opening.
toque = """
    .. .. .. .. .. 11 11 11 .. .. .. ..
    .. .. .. .. 11 11 11 11 11 .. .. ..
    .. .. .. 11 11 11 11 11 11 11 .. ..
    .. .. .1 11 11 11 11 11 11 11 1. ..
    .. .. .1 11 11 11 11 11 11 11 1. ..
    .. .. .. 11 11 11 11 11 11 11 .. ..
    .. .. .. .. 11 11 11 11 11 .. .. ..
    .. .. .. .. 11 11 11 11 11 .. .. ..
"""
chef.update({
    'K': toque.rstrip() + """
    .. .. .. .. 00 00 00 00 00 .. .. ..
    .. .. .. 00 00 aa aa aa aa .. .. ..
    .. .. .. 00 00 aa 00 00 aa .. .. ..
    .. .. .. 00 00 aa aa 10 aa .. .. ..
    .. .. .. 00 aa aa aa aa aa aa .. ..
    .. .. .. 00 00 aa aa aa aa .. .. ..
    .. .. .. .. 00 aa aa aa 00 .. .. ..
    .. .. .. .. .. aa aa aa aa .. .. ..
    .. .. .. .. .. .. aa aa aa .. .. ..
    """,
    'L': toque.rstrip() + """
    .. .. .. .. 00 00 00 00 00 .. .. ..
    .. .. .. .. 00 00 aa aa aa .. .. ..
    .. .. .. .. 00 aa aa aa aa .. .. ..
    .. .. .. .. 00 aa aa 00 aa .. .. ..
    .. .. .. 00 aa aa aa aa aa aa .. ..
    .. .. .. 00 00 aa aa aa aa aa .. ..
    .. .. .. .. 00 aa aa aa 00 .. .. ..
    .. .. .. .. .. aa aa aa aa .. .. ..
    .. .. .. .. .. .. aa aa aa .. .. ..
    """,
    'M': toque.rstrip() + """
    .. .. .. .. 00 00 00 00 aa .. .. ..
    .. .. .. 00 00 aa aa aa aa .. .. ..
    .. .. .. 00 00 aa aa 00 00 .. .. ..
    .. .. .. 00 00 aa aa 10 aa .. .. ..
    .. .. .. 00 00 aa aa aa aa aa .. ..
    .. .. .. 00 00 00 aa aa aa .. .. ..
    .. .. .. .. 00 00 aa aa 00 .. .. ..
    .. .. .. .. .. aa aa aa aa .. .. ..
    .. .. .. .. .. .. aa aa aa .. .. ..
    """
})

# The original sprite is 19 dots wide. Keep its left overhang and
# sloping brim, with the collar at row 17 of the cartridge sprite.
web_hat = """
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
"""
chef['N'] = web_hat.rstrip() + """
    .. .. .. .. .. 00 aa aa aa .. .. ..
    .. .. .. .. 00 00 aa 00 aa .. .. ..
    .. .. .. .. 00 00 aa 10 aa .. .. ..
    .. .. .. 00 00 00 aa aa aa aa .. ..
    .. .. .. .. 00 00 aa aa 00 .. .. ..
    .. .. .. .. .. 00 aa aa aa .. .. ..
    .. .. .. .. .. aa aa aa .. .. .. ..
"""

# For these studies sprite 1 draws single-dot shading over the base
# and white layers. The two speech frames use the same shading mask.
chef['O'] = chef['P'] = chef['Q'] = web_hat.rstrip() + """
    .. .. .. .. .. 00 aa aa aa .. .. ..
    .. .. .. .. .. 00 aa aa aa .. .. ..
    .. .. .. .. 00 00 aa aa aa .. .. ..
    .. .. .. 00 00 00 aa aa aa aa .. ..
    .. .. .. .. 00 aa aa aa aa .. .. ..
    .. .. .. .. .. 00 aa aa aa .. .. ..
    .. .. .. .. .. aa aa aa .. .. .. ..
"""
chef_shading = {
    # Each tuple is a row and a half-open horizontal span.
    'O': (0, (
        (10,11,13),(11,14,17),(12,16,17),
        (14,10,11),(14,16,18),(16,10,11),
    )),
    'P': (8, (
        (5,10,13),(6,8,11),(6,7,8),(7,8,10),(8,8,10),(9,9,10),
        (9,14,18),(10,11,13),(10,17,18),(11,11,12),(11,14,17),
        (12,11,12),(12,16,17),(13,10,12),(14,10,12),
        (14,16,18),(15,11,12),(16,10,11),
    )),
}
chef_shading['Q'] = (0, chef_shading['O'][1] + (
    (10,18,19),(11,18,19),(12,18,20),(13,20,21),(14,18,20),
    (15,18,19),(16,16,18),(17,16,17),
))

# A one-dot stroke of shadow covers half the black eye pixel.
chef['R'] = web_hat.rstrip() + """
    .. .. .. .. .. 00 aa aa aa .. .. ..
    .. .. .. .. .. 00 aa 00 aa .. .. ..
    .. .. .. .. 00 00 aa 00 aa .. .. ..
    .. .. .. 00 00 00 aa aa aa aa .. ..
    .. .. .. .. 00 aa aa aa 00 .. .. ..
    .. .. .. .. .. 00 aa aa aa .. .. ..
    .. .. .. .. .. aa aa aa .. .. .. ..
"""
chef_shading['R'] = (8, (
    (5,10,13),(6,8,11),(6,7,8),(7,8,10),(8,8,10),(9,9,10),
    (9,14,17),(10,11,13),(10,17,18),(11,11,12),(11,17,18),
    (12,11,12),(12,14,15),(13,11,12),(14,10,12),(14,16,18),
    (15,11,13),(16,10,12),
))


# Shorten N's nose by one multicolor dot. Keep a row of skin beneath
# the open lip on both profiles, including the narrower jaw in T.
short_nose = web_hat.rstrip() + """
    .. .. .. .. .. 00 aa aa aa .. .. ..
    .. .. .. .. 00 00 aa 00 aa .. .. ..
    .. .. .. .. 00 00 aa 10 aa .. .. ..
    .. .. .. 00 00 00 aa aa aa .. .. ..
"""
chef['S'] = short_nose + """    .. .. .. .. 00 00 aa aa 00 .. .. ..
    .. .. .. .. .. 00 aa aa aa .. .. ..
    .. .. .. .. .. aa aa aa aa .. .. ..
"""
chef['T'] = short_nose + """    .. .. .. .. 00 00 aa 00 .. .. .. ..
    .. .. .. .. .. 00 aa aa .. .. .. ..
    .. .. .. .. .. aa aa aa .. .. .. ..
"""
# Last 17-row design, before the taller forehead and cheek.
chef['U'] = '\n'.join(chef['N'].strip().splitlines()[:14] + chef['S'].strip().splitlines()[14:])
chef_open = {'U': ((8,15),), 'S': ((8,15),), 'T': ((7,15),)}

# Previous cartridge profile.
chef["E"] = """
        .. .. .. .. .. 11 11 1. .. .. .. ..
        .. .. .. .1 11 11 11 11 1. .. .. ..
        .. .. .1 11 11 11 11 11 11 .. .. ..
        .. .. 11 11 11 11 11 11 11 1. .. ..
        .. .. 11 11 11 11 11 11 11 10 .. ..
        .. .. 01 11 11 10 01 11 11 00 .. ..
        .. .. .. 01 10 11 11 11 11 .. .. ..
        .. .. .. .. 11 11 11 11 11 .. .. ..
        .. .. .. .. 11 11 11 11 11 .. .. ..
        .. .. .. .. 00 00 00 00 00 .. .. ..
        .. .. .. .. 00 00 aa aa aa .. .. ..
        .. .. .. .. 00 aa aa 00 aa .. .. ..
        .. .. .. 00 00 aa aa aa aa aa .. ..
        .. .. 00 00 00 00 aa aa aa .. .. ..
        .. .. .. 00 00 00 aa aa 00 .. .. ..
        .. .. .. .. 00 00 aa aa aa .. .. ..
        .. .. .. .. .. .. aa aa aa .. .. ..
"""
