"""Rebuild the VIC-II pictures and SID score from the project art and score."""
from pipeline.contracts import require
from pathlib import Path
from pipeline.cast import characters
from pipeline.faces import faces
import json
import argparse
import numpy as np
from PIL import Image

style='twilight'
content = Path('content')
from pipeline.contracts import ROOMS
rooms = ROOMS[:-1]
palette = (
    '000000 ffffff 883932 67b6bd 8b3f96 55a049 40318d bfce72 8b5429 574200 b86962 505050 787878 94e089 7869c4 9f9f9f'.split())
rgb = np.array([list(bytes.fromhex(c)) for c in palette],float)

def original(room):
    image=Image.open(content/f'art/room-{room}.png').convert('RGB').resize((320,150),Image.Resampling.NEAREST)
    if room=='dock':
        # The saved web picture has the old rod. Start with the empty quay.
        empty=Image.open(content/'art/change-dock-1-late.png').convert('RGB')
        image.paste(empty.resize((27,53),Image.Resampling.NEAREST),(206,62))
    return image

def picture(im,room,boot=False,change=None):
    pixels = np.array(im.resize((160,120),Image.Resampling.BOX),float)
    if room=='island':
        from pipeline.world import paths, route
        # Reserve a continuous ochre trail through a dark, low-detail forest.
        r,g,b=pixels.transpose(2,0,1)
        forest=(g>r+6)&(g>b)
        highlights=forest & (g>69)
        pixels[forest]=rgb[0]
        pixels[highlights]=rgb[5]
        trail=[point for points in paths.values() for point in route(points)]
        for x,y in trail:
            pixels[y-1:y+2,x]=rgb[0]
        for x,y in trail:
            pixels[y,x]=rgb[7]
    elif room in rooms and room!='beach':
        from pipeline.lighting import relight
        pixels=relight(im,room,rgb)
    pixels = pixels.reshape(15,8,40,4,3).transpose(0,2,1,3,4).reshape(600,32,3)
    # Choose three inks per cell by minimizing residual colour error.
    delta = (pixels[:,:,None,:]*1.05 - rgb)*[1,1.15,0.95]
    cost = (delta**2).sum(axis=3)
    # NPC silhouettes get first pick of the three available cell inks.
    layer=characters(content,room,boot)
    if room=='dock' and change!='rod_taken':
        # Lean the rod on the barrel rim. Reserve ink for the line and reel.
        def dot(x,y,ink):
            layer[(y//8)*40+x//4,(y%8)*4+x%4]=ink
        for y in range(54,87):
            dot(101+round((y-54)*9/32),y,8)
        for y in range(55,70):
            dot(100,y,15)
        for y in range(80,83):
            dot(108,y,15)
    mask=layer>=0
    cost[mask]=((rgb[layer[mask],None,:]-rgb)**2).sum(axis=2)*64
    if room=='beach':
        from pipeline.beach import paint
        art=paint(im,'twilight' if style=='classic' else style,change).reshape(15,8,40,4).transpose(0,2,1,3).reshape(600,32)
        indexed=((rgb[art[:,:,None]]-rgb)**2).sum(axis=3)
        y,x=divmod(np.arange(600),40)
        crab=(y>=10)&(y<=12)&(x>=16)&(x<=19)
        if style=='classic':
            # All beach variants need the same bitmap under the XOR masks.
            cost[crab]=indexed[crab]
        else:
            cost=indexed
    # For indexed art, a compromise color can waste a slot and turn the sky
    # behind a face pink. Restrict candidates to inks present in that cell.
    candidates = None
    if room in ('jungle','beach'):
        wanted=cost.argmin(axis=2)
        candidates=np.zeros((600,16),bool)
        candidates[np.arange(600)[:,None],wanted]=True
        candidates[:,0]=True
        if room=='beach':
            # Leave the rest of the approved beach conversion unchanged.
            candidates[~crab]=True
    # Keep every requested face ink, even if a background color would
    # reduce the average error more. Black is always available.
    for _,x,y,rows,*_ in faces.get(room,[]):
        for v in range(y//8,(y+len(rows)-1)//8+1):
            for u in range(x//4,(x+11)//4+1):
                cell=v*40+u
                inks=set(layer[cell]) - {-1,0}
                require(len(inks)<=3, f"convert.py: room {room} cell ({u},{v}): expected at most three inks, got {inks}")
                for ink in sorted(inks):
                    cost[cell,layer[cell]==ink]=1e12
                    cost[cell,layer[cell]==ink,ink]=0
    best = cost[:,:,0]
    codes = np.zeros_like(best,dtype=np.uint8)
    inks = []
    for code in range(1,4):
        error = np.minimum(best[:,:,None],cost).sum(axis=1)
        if candidates is not None: error[~candidates]=np.inf
        ink = error.argmin(axis=1)
        inks.append(ink.astype(np.uint8))
        new = cost[np.arange(600),:,ink]
        codes[new<best] = code
        best = np.minimum(best,new)
    bitmap = codes.reshape(-1,4) @ np.array([64,16,4,1],np.uint8)
    return bitmap.tobytes() + (inks[0]*16+inks[1]).tobytes() + inks[2].tobytes()

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--beach',choices=['classic','twilight','afterglow'],default='twilight')
    style=parser.parse_args().beach
    Path('data/rooms.bin').write_bytes(b''.join((picture(original(r),r) for r in rooms)))
    from pipeline import ending
    supper=Image.open(content/'art/supper.png').convert('RGB')
    stills=(ending.sea(False),ending.sea(True),ending.supper(supper))
    Path('data/ending.bin').write_bytes(b''.join(ending.encode(im,rgb) for im in stills))
    # Compare two drawings before VIC cell quantization. Where a leaf
    # moves away, reveal the original jungle at that exact coordinate.
    from pipeline.beach import paint
    beach=original('beach')
    still=paint(beach,style)
    bent=paint(beach,style,sway=True)
    y,x=np.nonzero(still!=bent)
    Path('data/fronds.bin').write_bytes(np.column_stack((x,y,bent[y,x])).astype('uint8').tobytes())
    Path('data/island.bin').write_bytes(picture(original('island'),'island'))
    songs = json.loads((content/'music.json').read_text())
    notes = ['-','.']
    score = bytearray()
    for name in ['title',*rooms,'battle','ending']:
        step = songs[name]['step']
        parts = [track['notes'].replace('|',' ').split() for track in songs[name]['tracks']
                 if track['instrument'] not in ('drum','choir')]
        if len(parts)==2:
            parts.append([n.split('+')[0] for n in parts[1]])
            parts[1] = [n.split('+')[-1] if '+' in n else '-' for n in parts[1]]
        require(len(parts)==3 and len(set(map(len,parts)))==1, f"convert.py: music.json {name}: expected three equal tracks, lengths {list(map(len,parts))}")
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
    def patch(before, after, room="beach",change=None):
        a,b = picture(before,room,change="fallen" if change=="picked" else None),picture(after,room,boot=True,change=change)
        def cell(data,i):
            return data[i*8:i*8+8]+bytes([data[4800+i],data[5400+i]])
        changed = [i for i in range(600) if cell(a,i)!=cell(b,i)]
        patches.append(len(changed))
        for i in changed:
            patches.extend(i.to_bytes(2,'little')+cell(b,i))

    for room,num,x,y,width,change in [
        ('beach',1,0,102,None,'unlocked'), ('beach',2,52,104,None,'plugged'),
        ('beach',3,133,105,26,'fed'), ('beach',3,133,105,None,'bottle'),
        ('beach',4,186,128,None,'stick'), ('beach',5,254,34,None,'bare'),
        ('dock',1,206,62,None,'rod_taken'), ('jungle',1,168,105,None,None)]:
        im = original(room)
        late = im.copy()
        art = Image.open(content/f'art/change-{room}-{num}-late.png').convert('RGB')
        art = art.resize((art.width//4,art.height//4),Image.Resampling.NEAREST)
        if width:
            art = art.crop((0,0,width,art.height))
        late.paste(art,(x,y))
        patch(im,late,room,change)

    im = original('beach')
    fallen = im.copy()
    nut = Image.open(content/'art/object-beach-coconut.png').convert('RGB')
    fallen.paste(nut.resize((27,24),Image.Resampling.NEAREST).crop((8,8,18,18)),(235,127))
    patch(im,fallen,change='fallen')
    patch(fallen,im,change='picked')
    patch(im,im,change='launched')
    Path('data/changes.bin').write_bytes(patches)
