"""Run python face_preview.py after building barnacle.crt to refresh site/faces.html."""
from PIL import Image, ImageOps
from art_decode import bank, hero, pal, room
from faces import faces, plane, chef_mouth

# Columns are web, cartridge at rest, speaking, blinking and a palette study.
sheet = Image.new('RGBA', (32 * 5, 24 * 6))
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
    chef = Image.alpha_composite(body, hero(0, True)).crop((0,0,24,17))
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
                        name == 'pruitt' and j >= 4 and rows[j][i//2] == '7'):
                    base.putpixel((i,j), (0,0,0,0))
        start = 6000 + slot*64
        assert data[start:start+64] == plane(detail+eye+lips)
        poses = [data[start:start+64], plane(detail+eye+talk), plane(detail+blink+lips)]
        for col, pose in enumerate(poses, 1):
            face = base.copy()
            face.paste(pal[0]+(255,), (0,0,24,21), Image.frombytes('1',(24,21),bytes(pose[:63])))
            put(index, col, face.crop((0,0,24,len(rows))))
        index += 1
sheet.save('site/portraits.png')
