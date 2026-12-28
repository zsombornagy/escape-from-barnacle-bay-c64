"""Render diagrams from the packaged CRT and unfiltered 384x272 PAL VICE captures."""
from pathlib import Path
from pipeline.faces import faces, chef_mouth
from docs.tools.art_decode import bank, hero, pal, room
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFont

out = Path('docs/guide/images')
out.mkdir(parents=True, exist_ok=True)
shots = Path(sys.argv[1])
def capture(name):
    im=Image.open(shots/(name+'.png')).convert('RGB')
    assert im.size==(384,272)
    return im.crop((32,35,352,235))

def enlarge(im,n):
    return im.resize((im.width*n,im.height*n),Image.Resampling.NEAREST)

def sheet(images,labels,width,height):
    im=Image.new('RGB',(len(images)*width,height+50),'#17182e')
    pen=ImageDraw.Draw(im)
    for i,(pic,label) in enumerate(zip(images,labels)):
        x=i*width+width//2
        im.paste(pic,(x-pic.width//2,40+(height-pic.height)//2),pic if pic.mode=='RGBA' else None)
        pen.text((x,21),label,font=ImageFont.truetype('DejaVuSans.ttf',17),anchor='mm',fill='#8ce5cd')
    return im

portraits=[]
for i,name in enumerate(['beach','dock','tavern','shop','jungle','island']):
    web=Image.open(f'content/art/room-{name}.png').convert('RGB')
    data=bank(15 if name=='island' else i+4)
    scene=room(data)
    for slot,(actor,x,y,*_) in enumerate(faces.get(name,[])):
        # Sprite 6 or 7, stored after the room's color RAM.
        start=6000+64*slot
        mask=Image.frombytes('1',(24,21),data[start:start+63])
        scene.paste(pal[0],(x*2,y,x*2+24,y+21),mask)
        portraits.append(enlarge(scene.crop((x*2-4,y-2,x*2+28,y+20)),7))
    sheet([web,enlarge(scene,2)],['Web original','Commodore 64'],660,310).save(out/(name+'.png'))
sheet(portraits,['Pruitt','Hardtack','Molly','Quibble','Barnaby'],234,160).save(out/'faces.png')

# The VIC-II draws low-numbered sprites on top of high-numbered ones.
# The PAL playthrough captures one image per frame of the first cast.
# Use the middle of each five-frame interval to avoid the initial sprite swap.
cast=[enlarge(capture(f'fish{i:03}').crop((80,45,240,120)),4) for i in range(4,100,5)]
cast[0].save(out/'fishing.gif',save_all=True,append_images=cast[1:],loop=0,duration=100)

screen=capture('starting')
docks = capture('dock-cover')
docks.save('site/docks.png')
card = Image.new('RGB', (1200, 630), '#0c0d20')
card.paste(docks.resize((960, 600), Image.Resampling.NEAREST), (120, 15))
card.save('site/share.png')
crab=[enlarge(capture(path.stem).crop((120,76,180,106)),10)
      for path in sorted(shots.glob('crab*.png'))]
assert len(crab)==130, 'Record the PAL walkthrough with PREVIEW=1'
crab[0].save(out/'crab.gif',save_all=True,append_images=crab[1:],loop=0,duration=40)
scene=room(bank(4))
# The first dialogue capture may land on either half of a syllable.
title=capture('title').crop((0,0,320,120))
speaking=title.copy()
head=Image.alpha_composite(hero(0,False,chef_mouth()),hero(0,True))
speaking.paste(head,(100,69),head)
assert capture('first').crop((0,0,320,120)) in (title,speaking)
combined=Image.new('RGB',(320,200))
for name,pic,pos in [('room',scene,(0,0)),('body',hero(0,False),(100,69)),
                     ('detail',hero(0,True),(100,69)),('pointer',None,(0,0)),
                     ('panel',screen.crop((0,120,320,200)),(0,120))]:
    layer=Image.new('RGBA',combined.size)
    if name=='pointer':
        pen=ImageDraw.Draw(layer)
        for x,y,ink in [(153,50,0),(152,49,7)]:
            for a,b in [(2,6),(10,14)]:
                pen.line((x+a-(a==2),y+8,x+b+(a==10),y+8),pal[ink])
                pen.line((x+8,y+a,x+8,y+b),pal[ink])
    else:
        layer.paste(pic,pos)
    layer.save(out/(name+'.png'))
    combined.paste(layer,(0,0),layer)
still=Image.alpha_composite(Image.open(out/'room.png'),Image.open(out/'body.png'))
still=Image.alpha_composite(still,Image.open(out/'detail.png'))
assert still.convert('RGB').crop((0,0,320,120)) == capture('title').crop((0,0,320,120))
diff=ImageChops.difference(combined,screen)
assert not diff.getbbox(),diff.getbbox()

# Equal physical areas, with grid lines at independently addressable pixels.
def pixel_grid(x, y, step):
    crop = screen.crop((x, y, x + 8, y + 8))
    grid = enlarge(crop, 32)
    pen = ImageDraw.Draw(grid)
    for row in range(8):
        for col in range(0, 8, step):
            if step == 2:
                assert crop.getpixel((col, row)) == crop.getpixel((col + 1, row))
            pen.rectangle((col*32, row*32, (col+step)*32-1, (row+1)*32-1),
                          outline='#464860')
    return grid

sheet([pixel_grid(272, 12, 2), pixel_grid(112, 192, 1)],
      ['Palm leaf  ·  4 × 8', 'W in WALK TO  ·  8 × 8'], 300, 272).save(out/'pixels.png')

# Show each input to the composition even in a static Markdown reader.
layers = []
for name in ('room', 'body', 'detail'):
    with Image.open(out/(name+'.png')) as layer:
        crop = layer.crop((96, 68, 128, 112))
        backing = Image.new('RGBA', crop.size, '#514864')
        layers.append(enlarge(Image.alpha_composite(backing, crop), 5))
layers.append(enlarge(combined.crop((96, 68, 128, 112)), 5))
sheet(layers, ['Beach', 'Body', 'White detail', 'Combined'], 180, 236).save(out/'layers.png')

body,detail=hero(0,False),hero(0,True)
full=Image.alpha_composite(body,detail)
sheet([enlarge(p,7) for p in (body,detail,full)],['Multicolor','High resolution','Combined'],240,320).save(out/'sprite.png')
walk=[Image.alpha_composite(hero(i,False),hero(i,True)) for i in range(1,7)]
sheet([enlarge(p,5) for p in walk],[str(i) for i in range(1,7)],148,230).save(out/'stride.png')

# Compare room data before and after the coconut drops, redrawing whole cells.
records=memoryview(Path('data/changes.bin').read_bytes())
beach=bytearray(bank(4))
marked=enlarge(scene,2)
pen=ImageDraw.Draw(marked)
for index in range(10):
    count=records[0]
    for j in range(count):
        rec=records[1+j*12:13+j*12]
        if index not in (5,8): continue
        cell=int.from_bytes(rec[:2],'little')
        beach[cell*8:cell*8+8]=rec[2:10]
        beach[4800+cell],beach[5400+cell]=rec[10:12]
        x,y=cell%40*16,cell//40*16
        pen.rectangle((x,y,x+15,y+15),outline='#ff6cdb',width=2)
    records=records[1+12*count:]
sheet([marked,enlarge(room(beach),2)],['Cells to replace','After the drop'],660,260).save(out/'patch.png')

for file,views,labels in [
    ('opening',['title','first'],['Title card','First line of dialogue']),
    ('questions',['barnaby','barnaby-later'],['First meeting','After learning more']),
    ('adventure',['dock2','duel2'],['Port 2 controls','Boast Battle'])]:
    sheet([enlarge(capture(name),2) for name in views],labels,660,420).save(out/(file+'.png'))
enlarge(screen,3).save(out/'screen.png')
data=Path('data/icons.bin').read_bytes()
count=len(data)//8
icons=Image.frombytes('1',(8,len(data)),data)
strip=Image.new('RGB',(10*count,10),'#0c0d20')
for n in range(count):
    strip.paste('#ffcb6b',(1+n*10,1,9+n*10,9),icons.crop((0,n*8,8,n*8+8)))
enlarge(strip,7).save(out/'icons.png')

# Compare every visible foreground pixel with the stationary scene during the walk.
from pipeline.depth import foreground,palm_center
# A foreground check alone misses bands from the old, wider trunk.
# Immediately to the left of the mask we expect jungle, then clear sand.
for y in range(70,109):
    center=palm_center(y)
    for x in range(center-5,center-2):
        assert scene.getpixel((2*x,y))==pal[0 if y<75 else 9],(x,y)
frames=[]
for i in range(67,138):
    shot=capture(f'depth{i:03}')
    for y in range(54,107):
        for x in range(234,320):
            if foreground(x//2,y):
                assert shot.getpixel((x,y))==scene.getpixel((x,y)),(i,x,y)
    frames.append(enlarge(shot.crop((200,54,320,109)),6))
frames[0].save(out/'crossing.gif',save_all=True,append_images=frames[1:],loop=0,duration=42)

walk=[]
for pattern in ('walk*.png','pub*.png'):
    for path in sorted(shots.glob(pattern)):
        walk.append(enlarge(capture(path.stem),2))
walk[0].save('docs/walk.gif',save_all=True,append_images=walk[1:],loop=0,duration=40)

# Each stop at the pose countdown gives us one PAL frame. Some actions
# follow a line of speech, so clips start at the effect, not the mouse click.
def action_frames(n):
    paths=sorted(shots.glob(f'act{n:02}-*.png'))
    assert paths, 'Capture the PAL playthrough with ACTIONS=1 and PREVIEW=1'
    return [capture(p.stem).crop((0,0,320,120)) for p in paths]

def action_gif(name,frames):
    times=[20]*len(frames)
    times[-1]+=650
    frames[0].save(out/(name+'.gif'),save_all=True,append_images=frames[1:],
                   loop=0,duration=times,disposal=1,optimize=True)

def clip(n,after):
    return action_frames(n)+[capture(after).crop((0,0,320,120))]*18

# The guarded bottle and the one left behind must match the painted
# pixels exactly. Extra inks in either cell can recolor the neck or note.
from pipeline.beach import paint
from pipeline.convert import original
painted=paint(original('beach'),'twilight')
unguarded=capture('fed')
for y in range(89,102):
    for x in range(160,168):
        assert scene.getpixel((x,y))==unguarded.getpixel((x,y))==pal[painted[y,x//2]],(x,y)

beach_actions=clip(2,'fallen')+action_frames(3)+clip(4,'fed')
# The first 38 PAL ticks precede the coconut drop. Only the six fronds
# may change in the canopy, including the pixels they uncover.
from pipeline.beach import fronds
leaves=Image.new('L',(160,60))
for sway in (False,True):
    fronds(ImageDraw.Draw(leaves),sway)
leaves=leaves.resize((320,60),Image.Resampling.NEAREST)
rest=beach_actions[0].crop((0,0,320,60))
moved=False
for tick,im in enumerate(beach_actions[:38]):
    delta=ImageChops.difference(rest,im.crop((0,0,320,60)))
    for y in range(60):
        for x in range(320):
            if delta.getpixel((x,y))!=(0,0,0):
                assert leaves.getpixel((x,y)),('Moving background',tick,x,y)
                moved=True
assert moved, 'The palm should shake before the coconut falls'
action_gif('coconut',[enlarge(im,3) for im in beach_actions])

# Present the three reactions side by side, in the same time scale.
sequences=[action_frames(n) for n in (9,10,12)]
# Only Barnaby's old and new silhouettes may differ from the planted pose.
# Include sprite 6, whose black dots can extend beyond the bitmap profile.
from pipeline.cast import characters
layer=characters(Path('content'),'jungle',boot=True)
layer=layer.reshape(15,40,8,4).transpose(0,2,1,3).reshape(120,160)
body=Image.fromarray((layer>=0).astype('uint8')*255).resize((320,120),Image.Resampling.NEAREST)
_,x,y,*_=faces['jungle'][0]
body.paste(255,(2*x,y,2*x+24,y+21),Image.frombytes('1',(24,21),bank(8)[6000:6063]))
heights=([2]*3+[4]*5+[2]*3+[0]*5)*3
for jig in (sequences[0],action_frames(17)):
    for tick,(pic,height) in enumerate(zip(jig,heights,strict=True)):
        allowed=ImageChops.lighter(body,ImageChops.offset(body,0,-height))
        delta=ImageChops.difference(pic,jig[-1])
        delta.paste((0,0,0),(0,0,320,120),allowed)
        assert not delta.getbbox(),('Moving jungle',tick,delta.getbbox())

reactions=[]
for tick in range(max(map(len,sequences))):
    row=Image.new('RGB',(316,80))
    for j,(seq,x) in enumerate(zip(sequences,(116,115,187))):
        im=seq[min(tick,len(seq)-1)]
        row.paste(im.crop((x,23,x+104,103)),(j*106,0))
    reactions.append(enlarge(row,3))
action_gif('reactions',reactions)

quay=action_frames(13)+action_frames(14)
action_gif('dinghy',[enlarge(im.crop((0,48,140,120)),5) for im in quay])

# The two sea scenes are split across three banks apiece. Compare the
# VIC output against the unsplit source to catch any transfer errors.
ending=Path('data/ending.bin').read_bytes()
for i,line in enumerate((12,13,21)):
    actual=capture(f'ending{line:02}').crop((0,0,320,120))
    expected=room(ending[6000*i:6000*(i+1)])
    assert not ImageChops.difference(actual,expected).getbbox(),line
action_gif('departure',[enlarge(im,3) for im in action_frames(16)])
