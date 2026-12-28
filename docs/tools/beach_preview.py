"""Render both beach variants after make beaches, using the current sprite."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from docs.tools.art_decode import cart, hero, room

assert Path('twilight.crt').read_bytes() == cart, 'Rebuild with make beaches'
sheet = Image.new('RGB', (1328, 308), '#101028')
pen = ImageDraw.Draw(sheet)
font = ImageFont.truetype('DejaVuSans.ttf', 22)
chef = Image.alpha_composite(hero(0, False), hero(0, True))
for x, name in [(16, 'Twilight'), (672, 'Afterglow')]:
    crt = Path(name.lower()+'.crt').read_bytes()
    start = 64 + 4*8208 + 16
    scene = room(crt[start:start+6000])
    scene.paste(chef, (100,69), chef)
    pen.text((x,26), name, fill='#8ce5cd', font=font, anchor='lm')
    sheet.paste(scene.resize((640,240), Image.Resampling.NEAREST), (x,52))
sheet.save('docs/beaches.png')
