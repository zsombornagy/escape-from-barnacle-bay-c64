"""Render diagrams from the packaged CRT and unfiltered 384x272 PAL VICE captures."""
from pathlib import Path
from faces import faces
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFont

out = Path('docs/guide/images')
out.mkdir(parents=True, exist_ok=True)
shots = Path(sys.argv[1])
cart = Path('barnacle.crt').read_bytes()
pal = [bytes.fromhex(c) for c in (
    '000000 ffffff af3c58 7ef3d6 aa40f5 62d532 2c3dec ffff46 '
    'b7631e 775300 ee7b95 626262 949494 b7ff86 7385ff cdcdcd').split()]
pal = [tuple(c) for c in pal]

def bank(n):
    start=64+n*8208+16
    return cart[start:start+8192]

def capture(name):
    im=Image.open(shots/(name+'.png')).convert('RGB')
    assert im.size==(384,272)
    return im.crop((32,35,352,235))

def room(data):
    im=Image.new('RGB',(320,120))
    for cell in range(600):
        c=data[4800+cell]
        inks=[0,c>>4,c&15,data[5400+cell]]
        for y,b in enumerate(data[cell*8:cell*8+8]):
            for x in range(8):
                ink=inks[(b>>(6-2*(x//2)))&3]
                im.putpixel((8*(cell%40)+x,8*(cell//40)+y),pal[ink])
    return im

def hero(frame,detail):
    im=Image.new('RGBA',(24,42))
    start=frame*256+(0 if detail else 128)
    for y in range(42):
        row=start+y//21*64+y%21*3
        for x in range(24):
            b=bank(9)[row+x//8]
            if detail:
                ink=(b>>(7-x%8))&1
            else:
                code=(b>>(6-2*((x%8)//2)))&3
                ink=[None,0,6 if y<21 else 9,10][code]
                if ink is None: continue
            if detail and not ink: continue
            im.putpixel((x,y),pal[ink]+(255,))
    return im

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
screen=capture('starting')
capture('walk038').crop((0,0,320,120)).save('site/twilight.png')
crab=[enlarge(capture(path.stem).crop((120,76,180,106)),10)
      for path in sorted(shots.glob('crab*.png'))]
assert len(crab)==130, 'Record the PAL walkthrough with PREVIEW=1'
crab[0].save(out/'crab.gif',save_all=True,append_images=crab[1:],loop=0,duration=40)
scene=room(bank(4))
assert capture('title').crop((0,0,320,120)) == capture('first').crop((0,0,320,120))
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
# Inventory icons occupy 14 eight-byte font slots.
icons=Image.frombytes('1',(8,112),Path('data/icons.bin').read_bytes())
strip=Image.new('RGB',(140,10),'#0c0d20')
for n in range(14):
    strip.paste('#ffcb6b',(1+n*10,1,9+n*10,9),icons.crop((0,n*8,8,n*8+8)))
enlarge(strip,7).save(out/'icons.png')

# Compare every visible foreground pixel with the stationary scene during the walk.
from depth import foreground
frames=[]
for i in range(40,83):
    shot=capture(f'depth{i:03}')
    for y in range(54,107):
        for x in range(234,320):
            if foreground(x//2,y):
                assert shot.getpixel((x,y))==scene.getpixel((x,y)),(i,x,y)
    frames.append(enlarge(shot.crop((200,54,320,109)),6))
frames[0].save(out/'crossing.gif',save_all=True,append_images=frames[1:],loop=0,duration=70)

walk=[]
for pattern in ('walk*.png','pub*.png'):
    for path in sorted(shots.glob(pattern)):
        walk.append(enlarge(capture(path.stem),2))
walk[0].save('docs/walk.gif',save_all=True,append_images=walk[1:],loop=0,duration=40)
