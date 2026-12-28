"""Render alternate dock portraits without changing the cartridge."""
from PIL import Image
from docs.tools.art_decode import bank, pal, room
from pipeline.faces import faces, plane, profile

previous = (*profile("""
            .. .. .. .. .. 66 66 66 .. .. .. ..
            .. .. .. 66 66 66 66 66 66 .. .. ..
            .. .. .. 66 77 66 66 66 66 66 .. ..
            .. .. .. 66 77 66 66 66 66 66 60 ..
            .. .. .. 00 00 77 77 77 60 00 0. ..
            77 70 00 00 aa aa aa 00 66 00 77 77
            77 77 77 aa aa aa aa 00 00 77 77 77
            77 77 77 aa aa aa aa aa a0 77 77 77
            77 77 aa aa aa aa aa aa 00 77 77 77
            77 77 77 a0 00 aa aa 00 00 77 77 77
            77 77 70 00 00 0a aa aa 00 77 77 77
            77 77 77 aa aa a0 aa aa 66 66 77 77
            77 77 77 aa aa aa aa 66 66 66 66 77
            77 77 77 aa aa aa aa 66 66 66 66 77
            .. .. .. aa aa aa 66 66 66 66 66 ..
            .. .. .. aa aa 66 66 77 66 66 .. ..
        """), [(8,6,2),(8,7,1)],[(7,7,3)],[(6,12,2)],[(6,12,3),(6,13,2)])
original, _, _, _, lips, talk = previous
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

# E and G. The gold window also supplies the single cap badge.
studies = [("""
.. .. .. 66 66 .. .. .. .. .. .. ..
.. .. .. 66 66 66 .. .. .. .. .. ..
.. .. .. 77 66 66 60 .. .. .. .. ..
.. .. .. 66 00 66 66 60 .. .. .. ..
.. .. 66 66 66 00 66 66 60 .. .. ..
77 70 00 00 0a a0 00 66 60 77 77 77
77 77 77 aa aa aa a0 00 00 77 77 77
77 77 77 aa aa aa 0a a0 77 77 77 77
77 77 aa aa aa aa aa 00 77 77 77 77
77 77 00 00 0a aa a0 00 77 77 77 77
77 70 00 00 00 aa a0 00 77 77 77 77
77 77 77 aa aa aa aa 66 66 77 77 77
77 77 77 aa aa aa 66 66 66 66 77 77
77 77 77 aa aa 66 66 66 66 66 77 77
""", [(8,6,1),(8,7,1)], 6,12),
("""
.. .. .. .. .. .. .. .. .. .. .. ..
.. .. .. 66 66 66 .. .. .. .. .. ..
.. .. .. 77 66 66 66 .. .. .. .. ..
.. .. .. 77 66 66 66 66 60 .. .. ..
.. .. 66 66 66 00 66 66 66 60 .. ..
77 77 00 00 00 00 00 66 66 60 77 77
77 70 00 aa aa aa 00 00 00 77 77 77
77 77 77 aa aa aa aa 00 00 77 77 77
77 77 77 aa aa aa 0a a0 77 77 77 77
77 77 aa aa aa aa aa 00 00 77 77 77
77 77 00 00 00 aa aa 00 00 77 77 77
77 70 00 00 00 0a aa 66 66 77 77 77
77 77 77 aa aa aa aa 66 66 66 77 77
77 77 77 aa aa aa 66 66 66 66 77 77
""", [(8,6,2),(8,7,1),(8,8,1)], 6,13)]


dock = room(bank(5))
x,y = 248,48
designs = [previous]
for cap,eye in zip(caps,eyes):
    rows,detail = profile(cap)
    designs.append((rows+original[12:],detail,eye,[(7,7,3)],lips,talk))
for art,eye,m,h in studies:
    rows,detail = profile(art)
    rows += ['777aaa666677' if h==13 else '777aa6666677',
             '776aa6676677' if h==13 else '776666676677']
    designs.append((rows,detail,eye,[(7,eye[-1][1],3)],[(m,h,2)],[(m,h,3),(m,h+1,2)]))

designs.insert(4, faces['dock'][0][3:])  # F comes from the game.

# Repaint just the six bitmap cells behind the detail sprite.
sheet = Image.new('RGB',(960,len(designs)*120))
for n,(rows,detail,eye,blink,closed,opened) in enumerate(designs):
    base = dock.copy()
    for j,row in enumerate(rows):
        assert len(row)==12
        for i,c in enumerate(row):
            if c=='.':
                if n==4 or j>=14: continue
                c='0' if j<2 else '7'
            base.paste(pal[int(c,16)],(x+i*2,y+j,x+i*2+2,y+j+1))
    if n==4:
        assert base==dock and plane(detail+eye+closed)==bank(5)[6000:6064]
    for v in range(y,y+16,8):
        for u in range(x,x+24,8):
            assert len(set(base.crop((u,v,u+8,v+8)).getdata())-{pal[0]})<=3
    for col,pose in enumerate([eye+closed,eye+opened,blink+closed]):
        scene=base.copy()
        mask=Image.frombytes('1',(24,21),bytes(plane(detail+pose)[:63]))
        scene.paste(pal[0],(x,y,x+24,y+21),mask)
        sheet.paste(scene,(col*320,n*120))
sheet.save('site/pruitt-dock.png')
Image.open('content/art/room-dock.png').crop((464,112,560,184)).save('site/pruitt-web.png')
