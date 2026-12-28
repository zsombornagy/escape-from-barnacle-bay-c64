"""Run python3 -m docs.tools.face_preview after building barnacle.crt to refresh site/faces.html."""
from PIL import Image, ImageOps
from docs.tools.art_decode import bank, hero, pal, room
from pipeline.faces import faces, plane, chef_mouth

# Columns are web, cartridge at rest, speaking, blinking and a palette study.
sheet = Image.new('RGBA', (32 * 5, 24 * 8))
heights = [22, 13, 18, 15, 11, 18]
inks = {
    15: 'c4c2ca a19ea8', 12: '887664', 11: '6c5c4a 36323e',
    10: 'c47a54 de9a70', 8: 'a05a40 c8823c', 9: '7c4030 7a401c 603016 945224 85653c',
    7: 'ffcc40 dcc288', 6: '2c28a0 221c84 181468 2e1660', 2: 'ae2818 861a10',
    4: '46207a 8a3a98', 5: '1f6028 15481e',
}
palette = {tuple(bytes.fromhex(c)): pal[i] for i, colors in inks.items() for c in colors.split()}

def put(index, column, pic):
    sheet.alpha_composite(pic, (column*32+(32-pic.width)//2, index*24+(24-pic.height)//2))

def reference(index, name):
    web = Image.open(f'content/sprites/{name}.png').convert('RGBA')
    web = web.crop((0, 0, web.width, heights[index]))
    if name not in ('fennimore', 'hardtack'):
        web = ImageOps.mirror(web)
    web = web.crop(web.getbbox())
    put(index, 0, web)
    study = web.copy()
    study.putdata([palette.get((r,g,b), pal[0])+(a,) for r,g,b,a in web.getdata()])
    put(index, 4, study)

reference(0, 'fennimore')
for column in range(1,4):
    body = hero(0, False, chef_mouth() if column == 2 else ())
    chef = Image.alpha_composite(body, hero(0, True)).crop((0,0,24,19))
    left = hero(7, False, chef_mouth(True) if column == 2 else ())
    mirrored = Image.alpha_composite(left, hero(7, True)).crop((0,0,24,19))
    assert mirrored == ImageOps.mirror(chef)
    put(0, column, chef.crop(chef.getbbox()))

index = 1
for number, location in enumerate(('dock','tavern','shop','jungle'), 5):
    data = bank(number)
    scene = room(data)
    for slot, (name,x,y,rows,detail,eye,blink,lips,talk) in enumerate(faces[location]):
        reference(index, 'hardtack' if name == 'captain' else name)
        base = scene.crop((2*x,y,2*x+24,y+21)).convert('RGBA')
        # Remove the surrounding room, including the yellow window behind Pruitt.
        for j in range(21):
            for i in range(24):
                if j >= len(rows) or rows[j][i//2] == '.' or (
                        name == 'pruitt' and 5 <= j and (j != 15 or i//2 != 7) and rows[j][i//2] == '7'):
                    base.putpixel((i,j), (0,0,0,0))
        start = 6000 + slot*64
        assert data[start:start+64] == plane(detail+eye+lips)
        poses = [data[start:start+64], plane(detail+eye+talk), plane(detail+blink+lips)]
        for col, pose in enumerate(poses, 1):
            face = base.copy()
            face.paste(pal[0]+(255,), (0,0,24,21), Image.frombytes('1',(24,21),bytes(pose[:63])))
            put(index, col, face.crop((0,0,24,max(len(rows),face.getbbox()[3]))))
        index += 1
# Preserve the previous A designs for comparison with the cartridge.
sheet.paste(Image.open('content/portraits-a.png'), (32,144))

# The speaking pose keeps the resting lip and opens onto the row below.
# Check the rendered pixels so a displaced mask or hidden stroke is caught.
black = pal[0]+(255,)
for y in range(0,sheet.height,24):
    rest = sheet.crop((32,y,64,y+24))
    speaking = sheet.crop((64,y,96,y+24))
    changes = [(x,j) for x in range(32) for j in range(24)
               if rest.getpixel((x,j)) != speaking.getpixel((x,j))]
    assert changes and all(rest.getpixel(pt)[3] and speaking.getpixel(pt)==black
                           for pt in changes), y
    assert any(j and rest.getpixel((x,j-1))==black for x,j in changes), y
    if y in (0,24):  # Current Fennimore and Pruitt profiles
        bottom = max(j for x,j in changes)
        for x,j in changes:
            if j == bottom:
                assert speaking.getpixel((x,j+1)) == pal[10]+(255,), (y,x,j)
sheet.save('site/portraits.png')
