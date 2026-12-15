"""Rebuild the VIC-II pictures and SID score from the supplied web edition."""
from pathlib import Path
from cast import characters
import re
import numpy as np
from PIL import Image

web = Path('_inbox/escape-from-barnacle-bay')
rooms = ['beach','dock','tavern','shop','jungle']
palette = (
    '000000 ffffff 883932 67b6bd 8b3f96 55a049 40318d bfce72 8b5429 574200 b86962 505050 787878 94e089 7869c4 9f9f9f'.split())
rgb = np.array([list(bytes.fromhex(c)) for c in palette],float)

def original(room):
    return Image.open(web/f'docs/art/room-{room}.png').convert('RGB').resize((320,150),Image.Resampling.NEAREST)

def picture(im,room,boot=False):
    pixels = np.array(im.resize((160,120),Image.Resampling.BOX),float)
    pixels = pixels.reshape(15,8,40,4,3).transpose(0,2,1,3,4).reshape(600,32,3)
    # Choose three inks per cell by minimizing residual colour error.
    delta = (pixels[:,:,None,:]*1.05 - rgb)*[1,1.15,0.95]
    cost = (delta**2).sum(axis=3)
    # NPC silhouettes get first pick of the three available cell inks.
    layer=characters(web,room,boot)
    mask=layer>=0
    cost[mask]=((rgb[layer[mask],None,:]-rgb)**2).sum(axis=2)*64
    best = cost[:,:,0]
    codes = np.zeros_like(best,dtype=np.uint8)
    inks = []
    for code in range(1,4):
        ink = np.minimum(best[:,:,None],cost).sum(axis=1).argmin(axis=1)
        inks.append(ink.astype(np.uint8))
        new = cost[np.arange(600),:,ink]
        codes[new<best] = code
        best = np.minimum(best,new)
    bitmap = codes.reshape(-1,4) @ np.array([64,16,4,1],np.uint8)
    return bitmap.tobytes() + (inks[0]*16+inks[1]).tobytes() + inks[2].tobytes()

Path('data/rooms.bin').write_bytes(b''.join((picture(original(r),r) for r in rooms)))
source = (web/'js/game/music.js').read_text()
notes = ['-','.']
score = bytearray()
for name in ['title',*rooms,'battle','ending']:
    step,body = re.search(name+r':\{step:([\d.]+)(.*?)\]\}',source,re.S).groups()
    parts = [s.replace('|',' ').split() for inst,s in re.findall(r"inst:'(\w+)'.*?notes:\"([^\"]+)\"",body)
             if inst not in ('drum','choir')]
    if len(parts)==2:
        parts.append([n.split('+')[0] for n in parts[1]])
        parts[1] = [n.split('+')[-1] if '+' in n else '-' for n in parts[1]]
    assert len(parts)==3 and len(set(map(len,parts)))==1
    score.extend([round(float(step)*50),len(parts[0])])
    for beat in zip(*parts):
        for chord in beat:
            n = chord.split('+')[-1]
            if n not in notes: notes.append(n)
            score.append(notes.index(n))
def freq(n):
    pitch = 'c d e f g a b'.split().index(n[0])
    midi = 12*(1+int(n[-1]))+[0,2,4,5,7,9,11][pitch]+('#' in n)
    return round(440*2**((midi-69)/12)*2**24/985248)
Path('data/music.bin').write_bytes(score)
Path('data/freq.bin').write_bytes(b''.join(freq(n).to_bytes(2,'little') for n in notes[2:]))

# Store only changed 8x8 cells. The crab and bottle share a source crop
# and a cell, so include the missing crab in the second change.
patches = bytearray()
def patch(before, after, room="beach"):
    a,b = picture(before,room),picture(after,room,boot=True)
    def cell(data,i):
        return data[i*8:i*8+8]+bytes([data[4800+i],data[5400+i]])
    changed = [i for i in range(600) if cell(a,i)!=cell(b,i)]
    patches.append(len(changed))
    for i in changed:
        patches.extend(i.to_bytes(2,'little')+cell(b,i))

for room,num,x,y,width in [
    ('beach',1,0,102,None), ('beach',2,52,104,None),
    ('beach',3,133,105,26), ('beach',3,133,105,None),
    ('beach',4,186,128,None), ('beach',5,254,34,None),
    ('dock',1,206,62,None), ('jungle',1,168,105,None)]:
    im = original(room)
    late = im.copy()
    art = Image.open(web/f'docs/art/change-{room}-{num}-late.png').convert('RGB')
    art = art.resize((art.width//4,art.height//4),Image.Resampling.NEAREST)
    if width:
        art = art.crop((0,0,width,art.height))
    late.paste(art,(x,y))
    patch(im,late,room)

im = original('beach')
fallen = im.copy()
nut = Image.open(web/'docs/art/object-beach-coconut.png').convert('RGB')
fallen.paste(nut.resize((27,24),Image.Resampling.NEAREST).crop((8,8,18,18)),(235,127))
patch(im,fallen)
patch(fallen,im)
Path('data/changes.bin').write_bytes(patches)
