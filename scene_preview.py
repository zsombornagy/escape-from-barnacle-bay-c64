"""Generate scene studies with the same bitmap encoder and black sprite masks as the game."""
from PIL import Image
from art_decode import bank, pal, room
from faces import faces, plane
from convert import picture, original
import cast_studies

def render(location, number, slot, name):
    actors=faces[location]
    current=actors[slot]
    data=bank(number)
    sheet=Image.new('RGB',(960,480))
    for n,actor in enumerate([current,*getattr(cast_studies,name)(current)]):
        actors[slot]=actor
        try:
            bitmap=picture(original(location),location)
        finally:
            actors[slot]=current
        if not n:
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
            if not n and not i:
                assert layer==data[6000+slot*64:6064+slot*64]
            frame.paste(pal[0],(x*2,y,x*2+24,y+21),Image.frombytes('1',(24,21),bytes(layer[:63])))
            assert frame not in frames, (name,n,i)
            frames.append(frame)
            sheet.paste(frame,(320*i,120*n))
    sheet.save('site/'+name+'-scene.png')

for args in [('tavern',6,0,'hardtack'),('tavern',6,1,'molly'),('shop',7,0,'quibble'),('jungle',8,0,'barnaby')]:
    render(*args)
