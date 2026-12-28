"""Generate scene studies with the same bitmap encoder and black sprite masks as the game."""
from PIL import Image
from docs.tools.art_decode import bank, pal, room
from pipeline.faces import faces, plane
from pipeline.convert import picture, original
from . import cast_studies

def render(location, number, slot, name):
    actors=faces[location]
    current=actors[slot]
    data=bank(number)
    designs=list(getattr(cast_studies,name)(current))
    if name=='hardtack':
        designs.insert(5,current)  # F
    elif name in ('barnaby','quibble'):
        designs.insert(0,designs.pop(1))  # Earlier A, then B
        designs.insert(2,current)
    else:
        designs.insert(0,current)
    sheet=Image.new('RGB',(960,120*len(designs)))
    for n,actor in enumerate(designs):
        actors[slot]=actor
        try:
            bitmap=picture(original(location),location)
        finally:
            actors[slot]=current
        if actor is current:
            assert bitmap==data[:6000]
        scene=room(bitmap)
        for k,(_,x,y,_,strokes,eye,blink,lips,talk) in enumerate(actors):
            if k!=slot:
                layer=data[6000+64*k:6064+64*k]
                scene.paste(pal[0],(x*2,y,x*2+24,y+21),Image.frombytes('1',(24,21),layer[:63]))
        _,x,y,_,strokes,eye,blink,lips,talk=actor
        frames=[]
        for i,pose in enumerate((eye+lips,eye+talk,blink+lips)):
            frame=scene.copy()
            layer=plane(strokes+pose)
            if actor is current and not i:
                assert layer==data[6000+slot*64:6064+slot*64]
            frame.paste(pal[0],(x*2,y,x*2+24,y+21),Image.frombytes('1',(24,21),bytes(layer[:63])))
            assert frame not in frames, (name,n,i)
            frames.append(frame)
            sheet.paste(frame,(320*i,120*n))
    sheet.save('site/'+name+'-scene.png')

for args in [('tavern',6,0,'hardtack'),('tavern',6,1,'molly'),('shop',7,0,'quibble'),('jungle',8,0,'barnaby')]:
    render(*args)

def beach():
    from docs.tools.art_decode import hero
    from pipeline.faces import chef_mouth
    keys=sorted([*cast_studies.chef,'V'])
    sheet=Image.new('RGB',(960,120*len(keys)))
    profiles={}
    for n,key in enumerate(keys):
        for col in range(3):
            scene=room(bank(4))
            body=hero(0,False,chef_mouth() if col==1 else ())
            person=Image.alpha_composite(body,hero(0,True))
            skin=8 if key=='Q' else 10
            if skin!=10:
                # Shared multicolor also affects the arms and neck.
                person.putdata([pal[skin]+(255,) if c[:3]==pal[10] else c
                                for c in person.getdata()])
            lips=cast_studies.chef_open.get(key,((7,14),(8,15)))
            if key!='V':
                # Earlier heads end two rows higher, at the old jacket collar.
                collar = (
                    '.. .. .. .. bb 11 aa aa 1b .. .. ..',
                    '.. .. .. bb bb b1 11 11 1b .. .. ..',
                    '.. .. .. bb bb bb 11 11 bb bb .. ..',
                    '.. .. bb bb bb bb 1b b1 bb bb .. ..',
                )
                for y,line in enumerate(collar,17):
                    line=line.replace(' ','')
                    for x,c in enumerate(line):
                        ink={'.':None,'b':6,'1':1,'a':skin}[c]
                        person.putpixel((x,y),(0,0,0,0) if ink is None else pal[ink]+(255,))
                for y,line in enumerate(cast_studies.chef[key].strip().splitlines()):
                    pairs=line.split()
                    assert len(pairs)==12
                    for i,pair in enumerate(pairs):
                        assert len(set(pair)-{'1'})<=1
                        if col==1 and (i,y) in lips:
                            assert pair=='aa'
                            pair='00'
                        for j,c in enumerate(pair):
                            if c=='a': c=hex(skin)[2:]
                            ink=(0,0,0,0) if c=='.' else pal[int(c,16)]+(255,)
                            person.putpixel((i*2+j,y),ink)
                if key in cast_studies.chef_shading:
                    ink,strokes=cast_studies.chef_shading[key]
                    for y,start,end in strokes:
                        assert 0<=start<end<=24 and 0<=y<21
                        person.paste(pal[ink]+(255,), (start,y,end,y+1))
                if key>='N':
                    for i,y in lips:
                        for x in (2*i,2*i+1):
                            assert person.getpixel((x,y))[:3]==pal[0 if col==1 else skin]
            if key=='U' and col<2:
                # The cartridge should match S except for N's nose.
                expected=profiles['S',col].copy()
                expected.paste(profiles['N',col].crop((18,13,20,14)),(18,13))
                assert person==expected
            if key in ('N','S') and col<2:
                profiles[key,col]=person
            scene.paste(person,(100,69),person)
            sheet.paste(scene,(320*col,120*n))
    sheet.save('site/fennimore-scene.png')
    compare_profiles(profiles)


def compare_profiles(profiles):
    # Rows follow the background controls. The fifth column holds the
    # untouched scenery for the Hide Fennimore toggle.
    views=[(4,100,69),(None,0,0),(4,104,69),(5,136,54),(6,120,53),(8,116,58)]
    sheet=Image.new('RGB',(5*32,28*len(views)))
    for row,(number,x,y) in enumerate(views):
        bg=room(bank(number)).crop((x-4,y-4,x+28,y+24)) if number else Image.new('RGB',(32,28),pal[11])
        sheet.paste(bg,(128,row*28))
        for i,key in enumerate(('N','S')):
            for pose in (0,1):
                frame=bg.copy()
                person=profiles[key,pose]
                frame.paste(person,(4,4),person)
                sheet.paste(frame,((2*pose+i)*32,row*28))
        if row==0:
            assert all(bg.getpixel((x,17))==pal[8] for x in (24,25))
    sheet.save('site/profile-scene.png')

beach()

# Original rooms include the cast, except for the movable chef.
for name,place,x,y in [('hardtack','tavern',73,73),('molly','tavern',263,65),
                       ('quibble','shop',222,70),('barnaby','jungle',178,80),
                       ('fennimore','beach',112,94)]:
    web=Image.open('content/art/room-'+place+'.png').convert('RGB')
    if name=='fennimore':
        chef=Image.open('content/sprites/fennimore.png').convert('RGBA')
        chef=chef.resize((chef.width*2,chef.height*2),0)
        web.paste(chef,(2*x-chef.width//2,2*y-22),chef)
    web.crop((2*x-48,2*y-36,2*x+48,2*y+36)).save('site/'+name+'-web.png')
