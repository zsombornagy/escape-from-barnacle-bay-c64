"""Drive the banked cartridge via VICE's text monitor, injecting port 2 reads."""
import re
import socket
from pathlib import Path

# Find the port load in the three consecutive engine banks, exactly
# where the cartridge bootstrap places them in RAM.
import sys, os
crt = Path(sys.argv[1] if len(sys.argv)>1 else 'barnacle.crt').read_bytes()
assert crt[:16]==b'C64 CARTRIDGE   ' and crt[23]==5
banks = [crt[i+16:i+8208] for i in range(64,len(crt),8208)]
engine = b''.join(banks[1:4])
pc = engine.index(bytes.fromhex('ad00dc49ff'))+0x0801+3
s = socket.create_connection(('127.0.0.1',int(os.getenv('PORT','6522'))),timeout=5)
s.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)

def cmd(c):
    s.sendall((c+'\n').encode())
    data=b''
    # On connection VICE can send a prompt before the first command's
    # response. Match the response as well as the final prompt.
    marker={'registers':b'.;', 'break':b'BREAK:', 'x':b'(Stop on',
            'm':b'>C:', 'io':b'>C:d410'}.get(c.split()[0],b'')
    while marker not in data or not re.search(rb'\(C:\$....\) $',data):
        chunk=s.recv(8192)
        assert chunk
        data+=chunk
    return data.decode('latin1')

preview=None
actions=0
def step(key=0):
    global preview
    if key:
        cmd(f'r a = ${255-key:02x}')
    global actions
    stop=cmd('x')
    if os.getenv('ACTIONS') and '#2 (Stop on' in stop:
        actions+=1
        tick=0
        while '#2 (Stop on' in stop:
            shot(f'act{actions:02}-{tick:03}')
            tick+=1
            assert tick<240
            stop=cmd('x')
        print('Motion',actions,tick)
        assert bitmap(0xd01c)==48  # The pointer sprites are single-colour again.
        assert 10<=tick<=160,tick
        if actions==1 and os.getenv('CHECK_HELD'):
            # No port reads during the pickup. The first sample after it
            # sees the button already down, then held for two more frames.
            line=screen()
            assert 'FIRE >' in line[9],line
            for _ in range(3):
                step(16)
                assert screen()==line, 'Held fire skipped the pickup line'
            step()
            print('Held fire preserved pickup dialogue')
    assert '#1 (Stop on' in stop,stop
    if preview is not None:
        if preview%2==0: shot(f'walk{preview:03}')
        preview+=1

def screen():
    data=cmd('m c258 c3e7')
    cells=[]
    for row in data.splitlines():
        if '>C:' in row:
            row=row[row.index('>C:'):]
            cells.extend(bytes.fromhex(row[9:60]))
    assert len(cells)==400,(len(cells),data[:120])
    return [''.join(chr(c+64 if c<32 else c) for c in cells[i:i+40]).strip()
            for i in range(0,400,40)]

def shot(name):
    directory=Path(os.environ.get('SHOTS','/tmp'))
    cmd(f'screenshot "{directory}/{name}.png" 2')

cmd('registers')
cmd(f'break {pc:04x}')
if os.getenv('ACTIONS'):
    # Stop at the countdown after each raster tick of holdPose.
    tick=engine.index(bytes.fromhex('aa ac a6 02 d0 0c 18 69 02 c9 05'))+0x0801+26
    cmd(f'break {tick:04x}')
step()
step()
def card(key,rows):
    import json
    prefix='#define '+key+' '
    line=next(s for s in Path('data/story.h').read_text().splitlines() if s.startswith(prefix))
    expected=json.loads(line[len(prefix):]).upper()
    assert ' '.join(s for s in rows if s)==expected,(key,rows,expected)

assert "ESCAPE" in screen()[0]
shot('title')
step(16)
step()
x,y=80,56
def tap():
    step(16)
    step()

def drain(expect='',ending=False):
    if ending:
        import json
        scripts=json.loads(Path('content/scripts.json').read_text())
        script=next(seq for seq in scripts.values() if ['win'] in seq)
        spoken=[op[1:] for op in script if op[0]=='say']
        cast=json.loads(Path('content/game.json').read_text())['cast']
    view=screen()
    lines=[]
    while 'FIRE >' in view[9]:
        lines.append(' '.join(t for t in view[2:9] if t))
        if ending:
            actor,text=spoken[len(lines)-1]
            assert lines[-1]==text.upper(),(lines[-1],text)
            assert view[0]==cast[actor]['name'].upper(),view
            shot(f'ending{len(lines):02}')
        tap()
        view=screen()
        assert len(lines)<32
    if ending: assert len(lines)==len(spoken)
    print(' / '.join(lines))
    assert expect in ' '.join(lines),(expect,lines,view)
    return view

# Wait beyond the former timeout, then hold fire through the next line.
shot('first')
first=screen()
# The first line is Fennimore's. Check both standing sprites, then skip
# a line and verify that neither orientation retains the open mouth.
def chef_lips():
    return tuple(int(cmd(f'm {a:04x} {a:04x}').split(f'>C:{a:04x}')[1].split()[0],16)
                 for a in (0xf3b5,0xfab3,0xf3b2,0xfab0))
closed=tuple(banks[9][offset] for offset in (0xb5,0x7b3,0xb2,0x7b0))
opened=(closed[0]^128,closed[1]^2,*closed[2:])
poses_seen=set()
for _ in range(160):
    poses_seen.add(chef_lips())
    step()
assert poses_seen=={closed,opened},poses_seen
assert screen()==first and first[0]=="FENNIMORE PIKE" and first[2]=="UGH... MY HEAD... WHERE IS EVERYONE?"
step(16)
second=screen()
for _ in range(320): step(16)
assert screen()==second and second[0]=="FENNIMORE PIKE" and "WHERE'S THE SHIP" in str(second)
step()
initial=drain('OFF THIS ISLAND')
assert chef_lips()==closed
assert not any(initial[1:5]),initial

def cursor(tx,ty):
    global x,y
    held=prev=0
    while (tx,ty)!=(x,y):
        key=(8 if tx>x else 4 if tx<x else 0)|(2 if ty>y else 1 if ty<y else 0)
        if key!=prev: held=0
        speed=1 if held<6 else 2 if held<16 else 3
        if (tx!=x and abs(tx-x)<speed) or (ty!=y and abs(ty-y)<speed):
            step()
            held=0
            speed=1
        step(key)
        x+=speed*((tx>x)-(tx<x))
        y+=speed*((ty>y)-(ty<y))
        prev=key
        held+=1
    step()

def click(tx,ty,expected='',walk=False):
    cursor(tx,ty)
    view=screen()
    assert expected in view[0],(tx,ty,expected,view)
    if expected=='USE FISHING ROD WITH WATER' and os.getenv('PREVIEW'):
        # Keep the final cast, when both inventory columns are populated.
        shot('dock-cover')
    step(16)
    step()
    if walk:
        if expected=='DRIFTWOOD':
            # Verify distinct hardware sprite frames before arrival.
            poses=set()
            for _ in range(44):
                step()
                poses.add(cmd('m c3fa c3fa').split('>C:c3fa')[1].split()[0])
            assert len(poses)>=5,poses
        for _ in range(350):
            view=screen()
            if 'FIRE >' in view[9] or 'FIRE TO PLAY AGAIN' in view[9]: break
            step()
    return screen()

buttons={'give':(7,164),'pick':(36,164),'use':(65,164),
         'open':(7,180),'look':(36,180),'push':(65,180),
         'close':(7,196),'talk':(36,196),'walk':(65,196)}
locations={'BARREL':(100,77),'DINGHY':(30,88),'DRIFTWOOD':(100,108),'PALM':(131,44),
 'COCONUT':(120,106),'CRAB':(74,94),'BOTTLE':(81,95),'DOCKS':(152,83),
 'ROD':(104,64),'WATER':(90,110),'PRUITT':(128,55),'RUSTY':(28,62),
 'HARDTACK':(36,60),'PARROT':(89,40),'BEACH':(5,94),'JUNGLE':(100,66),
 'BARNABY':(90,70),'CURIOS':(85,62),'MR QU':(110,56),'PADLOCK':(4,91)}

def pocket(item):
    for row,text in enumerate(screen()[1:],1):
        if item in text:
            for col in (87,126):
                cursor(col,124+8*row)
                if item in screen()[0].split(' WITH ')[-1].split(' TO ')[-1]:
                    step(16)
                    step()
                    return
    raise AssertionError((item,screen()))

def action(verb,name,item='',expect=''):
    print(verb,item,name,end=' ')
    click(*buttons[verb])
    if item: pocket(item)
    if name=='WATER' and item=='ROD':
        click(*locations[name],'USE FISHING ROD WITH WATER')
        heights=[]
        for _ in range(300):
            if bitmap(0xc3f8)==26:
                heights.append(bitmap(0xd00f))
                if expect=='SEAWEED' and os.getenv('PREVIEW'):
                    shot(f'fish{len(heights):03}')
            elif heights: break
            step()
        hz=50 if bitmap(0x2a6) else 60
        assert abs(len(heights)-2*hz)<=3 and heights.count(161)>=8,heights
        assert bitmap(0xc3f8)==24 and bitmap(0xc3f9)==25 and bitmap(0xc3ff)==31
    else:
        click(*locations[name],name,True)
    return drain(expect,ending=verb=='push' and name=='DINGHY' and expect=='DAMP')

def matrix_key(row,mask):
    # Simulate the low bit on CIA port B immediately after the selected
    # row is read, just like the joystick injection at the port A read.
    op=bytes((0xa9,row,0x8d,2,0xdc,0xad,1,0xdc,0x49,0xff))
    addr=engine.index(op)+0x0801+8
    stop=cmd(f'break {addr:04x}')
    ident=re.search(r'BREAK:\s*(\d+)',stop)[1]
    assert 'Stop on' in cmd('x')
    cmd('delete '+ident)
    cmd(f'r a = ${255-mask:02x}')
    step()
    step()

def number_key(n):
    matrix_key((128,2,4,8)[(n-1)//2],1 if n%2 else 8)

def answer(text,expect=''):
    view=screen()
    n=0
    for row,line in enumerate(view[1:],1):
        if line[:1].isdigit():
            n+=1
            assert int(line[0])==n,(line,view)
        if text in line:
            assert n
            if os.getenv('NUMBER_KEYS'):
                number_key(n)
            else:
                click(60,124+row*8)
            return drain(expect)
    raise AssertionError((text,view))

def double_fire(name,expect):
    click(*locations[name],name)
    tap()
    for _ in range(350):
        if 'FIRE >' in screen()[9]: break
        step()
    return drain(expect)

def bitmap(address):
    return int(cmd(f'm {address:04x} {address:04x}').split(f'>C:{address:04x}')[1].split()[0],16)

def crab_cycle(present):
    # One byte in each claw and one in the eye stalks.
    cells=(0xed04,0xed1c,0xed16)
    rest=tuple(banks[4][a-0xe000] for a in cells)
    samples=set()
    for i in range(260):
        step()
        row=tuple(bitmap(a) for a in cells)
        samples.add(row)
        if present and os.getenv('PREVIEW') and i%2==0:
            shot(f'crab{i:03}')
    if present:
        assert rest in samples
        for i in range(3): assert len({r[i] for r in samples})==2
        # The layer diagram uses the unmodified room bank.
        # VICE screenshots show the previous raster frame.
        for _ in range(260):
            step()
            previous,row=row,tuple(bitmap(a) for a in cells)
            if previous==row==rest: break
        else: raise AssertionError('Crab never returned to rest')
    else:
        assert len(samples)==1 and rest not in samples

crab_cycle(True)
shot('starting')
if os.getenv('CHECK_BEACH'):
    # Screen colours in the verb grid, and the feet of hardware sprite 2.
    def ink(row,col):
        return bitmap(0xd800+600+40*row+col)&15
    def feet():
        return ((bitmap(0xd004)-12)//2,bitmap(0xd005)-9)
    cursor(*locations['DRIFTWOOD'])
    assert 'LOOK AT DRIFTWOOD' in screen()[0]
    assert ink(5,6)==7 and ink(9,14)==13
    tap()
    for _ in range(24): step()
    assert 'FIRE >' in screen()[9] and feet()==(56,110)
    drain()
    click(95,100)
    hz=50 if bitmap(0x2a6) else 60
    for tick in range(1,2*hz+1):
        x1,y1=feet()
        assert not (65<x1<85 and 91<y1<104),(x1,y1)
        if tick==hz: assert x1==86,(x1,hz)
        step()
    assert feet()==(95,100),feet()
    click(*buttons['walk'])
    click(*locations['DRIFTWOOD'],'WALK TO DRIFTWOOD')
    for _ in range(hz): step()
    assert feet()==(100,114) and 'FIRE >' not in screen()[9]
    print('Beach controls, contextual colours, walking speed and crab detour passed',hz)
    s.sendall(b'quit\n')
    sys.exit()


if os.getenv('CHECK_SPLIT'):
    # Exercise pointer sprite DMA on both sides of the bitmap/text split.
    from PIL import Image
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as tmp:
        reference=None
        for ty in (56,119,123,128,134,115):
            cursor(40,ty)
            for i in range(65):
                step()
                path=Path(tmp)/'split.png'
                cmd(f'screenshot "{path}" 2')
                with Image.open(path) as capture:
                    edge={272:154,247:142}[capture.height]
                    # Exclude the cursor on the left and the changing verb text.
                    strip=capture.convert('RGB').crop((176,edge-2,352,edge+2)).tobytes()
                if reference is None: reference=strip
                assert strip==reference,('Unstable raster split',ty,i)
        cursor(80,56)


def island(name,expect=''):
    assert not any(screen()[1:])
    cursor(*buttons['use'])
    tap()
    cursor(87,164)
    tap()
    matrix_key(2,64)  # E (Use) must not override travel.
    cursor(*{'BEACH':(33,77),'JUNGLE':(80,40),'DOCKS':(119,65)}[name])
    assert screen()==["THE "+name]+['']*9,screen()
    click(x,y,name,True)
    return drain(expect)

if os.getenv('PREVIEW'):
    preview=0
    click(*locations['JUNGLE'],'JUNGLE',True)
    for _ in range(60): step()
    preview=None
    drain()
else:
    action('walk','JUNGLE')
shot('island')
assert bitmap(0xc3fa)==30 and bitmap(0xc3fc)==31
assert bitmap(0xc780+1) and bitmap(0xc7c0+6*3+1)
def map_feet():
    assert bitmap(0xc3fa)==30
    return ((bitmap(0xd004)+((bitmap(0xd010)&4)<<6)-12)//2,bitmap(0xd005)-35)

def road(click_at,stop):
    cursor(*click_at)
    assert not any(screen()),screen()
    tap()
    for i in range(200):
        if os.getenv('PREVIEW') and i<100:
            if stop==(119,65): shot(f'road{i:03}')
            if stop==(54,66): shot(f'return{i:03}')
        step()
    assert map_feet()==stop,(click_at,map_feet(),stop)

road((54,66),(54,66))
road((48,64),(48,64))  # Reverse on the same road.
road((69,53),(69,53))  # Cross the fork.
road((159,119),(119,65))  # Off-road click, no automatic entry.
cursor(33,77)
tap()
for _ in range(12): step()
assert 67<map_feet()[0]<119
road((90,54),(90,54))  # Cancel the beach exit mid-walk.
road((67,61),(67,61))
island('BEACH')
# Returning to the room we left restores the actual exit, not the boat.
assert (bitmap(0xd004),bitmap(0xd005))==(12+2*102,9+79)
action('walk','JUNGLE')
island('JUNGLE','MOURNING')
# Read sprite 2 on every frame as the cook passes the hermit and log.
def clearing(tx,ty,goal):
    cursor(tx,ty)
    tap()
    for _ in range(300):
        step()
        fx=(bitmap(0xd004)+((bitmap(0xd010)&4)<<6)-12)//2
        fy=bitmap(0xd005)-9
        assert not (78<fx<115 and fy<102),(fx,fy)
        if (fx,fy)==goal: return
    raise AssertionError((tx,ty,fx,fy,goal))

clearing(70,86,(70,86))
clearing(125,87,(125,87))
clearing(105,89,(105,102))
clearing(70,86,(70,86))
locations['OLD HERMIT']=locations['BARNABY']
view=action('talk','OLD HERMIT',expect='MOURN HIS BOOT')
assert 'SIGN' not in str(view) and 'HARDTACK' not in str(view)
shot('barnaby')
answer('GLUM','HARBOUR')
view=answer('WHO ARE YOU','SENIOR RESIDENT')
assert 'WHO ARE YOU' not in str(view)
assert 'PICK UP' in view[5]  # Goodbye was the only remaining option.
action('talk','BARNABY',expect='YOU AGAIN')
answer('WHO ARE YOU','BEETLES')
click(40,40)
drain('GOODBYE')
action('walk','BEACH')
island('BEACH')
double_fire('DINGHY','HOLE')
click(*locations['PADLOCK'],'LOOK AT PADLOCK')
drain('RUSTY')
if os.getenv('ACTIONS') and os.getenv('PREVIEW'):
    # Use act00 for the optional shake to preserve guide_art's numbering.
    actions=-1
    action('push','PALM')
    assert actions==0
action('pick','DRIFTWOOD',expect='STICK')
click(*locations['BOTTLE'],'LOOK AT BOTTLE')
drain('CORKED TIGHT')
action('use','PALM','STICK',expect='ON MY FOOT')
shot('fallen')
double_fire('COCONUT','DENTED')
action('give','CRAB','COCONUT',expect='GUARDING THE BOTTLE')
crab_cycle(False)
shot('fed')
double_fire('BOTTLE','GOT IT')
pocket('BOTTLE')
tap()
drain('CORK')
click(*buttons['look'])
pocket('NOTE')
drain('RUNNING AWAY')
shot('beach2')
if os.getenv('PREVIEW'):
    # Keep the pointer below both foreground objects during the crossing.
    click(*buttons['walk'])
    click(152,116,'DOCKS')
    for i in range(158):
        if i>=40: shot(f'depth{i:03}')
        step()
    drain()
else:
    action('walk','DOCKS')
island('DOCKS')
action('open','BARREL',expect='SMELL')
action('close','BARREL')
locations['DOCKMASTER']=locations['PRUITT']
view=double_fire('DOCKMASTER','PRUITT, DOCKMASTER')
assert 'SENIOR RESIDENT' not in str(view) and 'FISHING ROD' in str(view)
view=answer('NEED TO LEAVE','FORM 7-B')
assert 'SENIOR RESIDENT' in str(view)
answer('SENIOR RESIDENT','OLD BARNABY')
if not os.getenv('SKIP_OFFER'):
    answer('FISHING ROD','HELP YOURSELF')
answer('GOODBYE')
def check_form(label):
    row=next(i for i,line in enumerate(screen()[1:],1) if label in line)
    for col in (87,126):
        cursor(col,124+8*row)
        assert screen()[0]=='LOOK AT '+label,screen()
        assert screen()[row].endswith(label),screen()

check_form('BLANK FORM')
action('pick','ROD',expect='TAKE IT IF YOU LIKE' if os.getenv('SKIP_OFFER') else 'AT LAST')
for catch in ('SEAWEED','BENT FORK','BOOT','TIN CAN','BONES','MORE SEAWEED'):
    action('use','WATER','ROD',expect=catch)
assert all(k in str(screen()[1:]) for k in ('SEAWEED','FORK','TIN','BONES'))
action('use','WATER','BONES',expect='ENOUGH OF THE SEA')
click(*buttons['use'])
pocket('FORK')
pocket('SEAWEED')
drain('SPAGHETTI')
click(*buttons['use'])
pocket('FORK')
pocket('FORK')
drain('MERMAID')
shot('dock2')
def check_tavern_entry():
    # Sprite 2 is the upper white layer of the left-facing standing pose.
    assert (bitmap(0xd004),bitmap(0xd005),bitmap(0xc3fa))==(12+2*66,9+94,232)

click(*locations['RUSTY'],'RUSTY',True)
check_tavern_entry()
assert 'LANDLUBBER' in str(screen())
def voice3():
    data=cmd('io d400')
    return bytes.fromhex(' '.join(data.split('>C:d410')[1].split()[:5]))
step()
assert voice3()[3:5]==bytes([0x29,0x97])
# The tavern greeting animates Hardtack. Watch his mouth, blink,
# Molly's blink and Polly's wing over a full eight-bit frame cycle.
addresses=(0xc7b2,0xc7a0,0xc7d5,0xe5ab)
rest=[banks[6][6000+a-0xc780 if a<0xe000 else a-0xe000] for a in addresses]
samples=[]
for i in range(410):
    if os.getenv('PREVIEW') and i%2==0:
        shot(f'pub{i:03}')
    samples.append([bitmap(a) for a in addresses])
    step()
for j,a in enumerate(addresses):
    values={row[j] for row in samples}
    assert len(values)==2 and rest[j] in values,(hex(a),values,rest[j])
assert all(row[0]==rest[0] for row in samples[-50:])
# Openings in a continuous phrase must be at least 12 music ticks apart.
starts=[i for i in range(1,len(samples)) if samples[i-1][0]==rest[0] and samples[i][0]!=rest[0]]
assert len(starts)>5 and min(b-a for a,b in zip(starts,starts[1:]))>=11,starts
assert 'LANDLUBBER' in str(screen())
tap()
assert voice3()[3:5]==bytes([0x29,0x97])
locations['MOLLY']=(132,57)
locations['BARTENDER']=locations['MOLLY']
view=action('talk','BARTENDER')
assert 'BARTENDER' in view[0]
view=answer('WHO ARE YOU','START THE GOOD ONES')
assert 'MOLLY' in view[0]
assert 'ALMOST' not in str(view)
view=answer('BIG FELLOW','ALMOST')
answer('ALMOST','OLD BARNABY')
answer('GOODBYE')
view=action('talk','HARDTACK')
assert 'CHALLENGE' not in str(view)
answer('WHO ARE YOU','HORATIO')
view=answer("WHAT'S A BOAST",'COMEBACK')
assert 'CHALLENGE' in str(view)
answer('IF I WIN','COMPASS')
view=answer('CHALLENGE','SERPENT')
wrong=next(s for s in ['NICE HAT','MY MUM','ONIONS','LADLES','SO\'S YOUR FACE','SOUFFLE'] if s in str(view))
answer(wrong,'REAL COMEBACKS')
assert 'PICK UP' in screen()[5]
locations['DOCKS']=(66,60)
action('walk','DOCKS')
action('walk','BEACH')
island('JUNGLE')
view=action('talk','BARNABY')
assert 'SIGN' in str(view) and 'CAPTAIN' in str(view)
shot('barnaby-later')
answer('CAPTAIN','MOURNING')
answer('SIGN','FREEZIN')
answer('GOODBYE')
action('give','BARNABY','BLANK FORM',expect='FREEZIN')
action('give','BARNABY','BOOT',expect='DOUBLOON')
action('talk','BARNABY',expect='BOOT FINDER')
view=answer('SIGN','MARK')
assert 'SIGN' not in str(view)
shot('barnaby-signed')
answer('CAPTAIN','GARDEN HOSE')
answer('GOODBYE')
check_form('SIGNED FORM')
action('walk','BEACH')
island('BEACH')
locations['DOCKS']=(152,83)
action('walk','DOCKS')
island('DOCKS')
action('walk','CURIOS',expect='WELCOME')
shot('quibble')
view=action('talk','MR QU')
assert 'FIVE HUNDRED' not in str(view) and 'BISCUIT' not in str(view)
answer('WHAT DO YOU SELL','CURIOS')
answer('FIVE HUNDRED','HARDTACK')
view=answer('BISCUIT','1712')
assert 'BISCUIT' not in str(view)
answer('GOODBYE')
locations['DOCKS']=(14,60)
action('walk','DOCKS')
action('walk','RUSTY')
check_tavern_entry()
action('give','PARROT','BISCUIT',expect='NOT TO LAUGH')
action('talk','HARDTACK')
answer('CHALLENGE')
shot('duel2')
answer('GARDEN','HOSE')
answer('LAUGH','LAUGHING')
answer('RUNNING','GOT THE COMPASS')
assert 'PICK UP' in screen()[5]
action('talk','HARDTACK',expect='HUMILIATED')
locations['DOCKS']=(66,60)
action('walk','DOCKS')
action('give','PRUITT','SIGNED FORM',expect='APPROVED')
action('walk','BEACH')
island('BEACH')
action('use','DINGHY','CORK')
action('use','PADLOCK','KEY',expect='PAPERWORK')
view=action('push','DINGHY',expect='DAMP')
shot('end')
card('END_TAIL',view[3:4])
tap()
assert 'ESCAPE' in screen()[0]
if os.getenv('ACTIONS'):
    assert actions==18,actions
s.sendall(b'quit\n')
