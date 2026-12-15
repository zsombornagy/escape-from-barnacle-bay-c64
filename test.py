"""Drive the banked cartridge via VICE's text monitor, injecting port 2 reads."""
import re
import socket
from pathlib import Path

# Find the port load in the three consecutive engine banks, exactly
# where the cartridge bootstrap places them in RAM.
crt = Path('barnacle.crt').read_bytes()
assert crt[:16]==b'C64 CARTRIDGE   ' and crt[23]==5
banks = [crt[i+16:i+8208] for i in range(64,len(crt),8208)]
engine = b''.join(banks[1:4])
pc = engine.index(bytes.fromhex('ad00dc49ff'))+0x0801+3
s = socket.create_connection(('127.0.0.1',6522),timeout=5)
s.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)

def cmd(c):
    s.sendall((c+'\n').encode())
    data=b''
    # On connection VICE can send a prompt before the first command's
    # response. Match the response as well as the final prompt.
    marker={'registers':b'.;', 'break':b'BREAK:', 'x':b'#1 (Stop on',
            'm':b'>C:', 'io':b'>C:d410'}.get(c.split()[0],b'')
    while marker not in data or not re.search(rb'\(C:\$....\) $',data):
        chunk=s.recv(8192)
        assert chunk
        data+=chunk
    return data.decode('latin1')

def step(key=0):
    if key:
        cmd(f'r a = ${255-key:02x}')
    assert 'Stop on' in cmd('x')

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
    cmd(f'screenshot "/tmp/{name}.png" 2')

cmd('registers')
cmd(f'break {pc:04x}')
step()
step()
assert "ESCAPE" in screen()[0]
step()
step(16)
step()
x,y=80,56
initial=screen()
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
    step(16)
    step()
    if walk:
        if expected=='DRIFTWOOD':
            # Verify distinct hardware sprite frames before arrival.
            poses=set()
            for _ in range(24):
                step()
                poses.add(cmd('m c3fa c3fa').split('>C:c3fa')[1].split()[0])
            assert len(poses)>=5,poses
        cmd('ignore 1 9b')
        step()
    return screen()

buttons={'give':(7,164),'pick':(36,164),'use':(65,164),
         'open':(7,180),'look':(36,180),'push':(65,180),
         'close':(7,196),'talk':(36,196),'walk':(65,196)}
locations={'BARREL':(100,77),'ROWBOAT':(30,88),'DRIFTWOOD':(100,108),'PALM':(131,44),
 'COCONUT':(120,106),'CRAB':(74,94),'BOTTLE':(81,95),'DOCKS':(152,83),
 'ROD':(110,64),'HARBOUR':(90,110),'PRUITT':(128,55),'RUSTY':(28,62),
 'HARDTACK':(36,60),'PARROT':(89,40),'BEACH':(5,94),'JUNGLE':(100,66),
 'BARNABY':(90,70),'CURIOS':(85,62),'MR QU':(110,56),'PADLOCK':(4,91)}

def pocket(item):
    for row,text in enumerate(screen()[5:]):
        if item in text:
            for col in (87,126):
                cursor(col,164+8*row)
                if item in screen()[0]:
                    step(16)
                    step()
                    return
    raise AssertionError((item,screen()))

def action(verb,objectName,item='',expect=''):
    click(*buttons[verb])
    if item: pocket(item)
    view=click(*locations[objectName],objectName,True)
    print(verb,item,objectName,' '.join(view[1:4]))
    assert expect in ' '.join(view),view

def answer(text):
    for r,line in enumerate(screen()[4:]):
        if text in line:
            click(60,156+r*8)
            return
    raise AssertionError((text,screen()))

def double_fire(name,expect):
    click(*locations[name],name)
    step(16)
    step()
    cmd('ignore 1 9b')
    step()
    view=screen()
    assert expect in ' '.join(view[1:5]),view
    print('double fire',name,expect)

# A held button and two widely spaced presses must only walk.
cursor(*locations['ROWBOAT'])
for _ in range(30): step(16)
step()
step(16)
step()
step()
initial=screen()
assert not any(initial[1:5]),initial
for _ in range(26): step()
double_fire('ROWBOAT','HOLE')
double_fire('PADLOCK','LOCKED')
# A bare walk clears the last reply immediately and keeps the verbs intact.
verbs=screen()[5:]
click(60,112)
for _ in range(52):
    view=screen()
    assert not any(view[1:5]) and view[5:]==verbs,view
    step()
action('pick','DRIFTWOOD',expect='STICK')
action('use','PALM','STICK',expect='THWACK')
double_fire('COCONUT','DENTED')
action('give','CRAB','COCONUT')
action('pick','BOTTLE')
pocket('BOTTLE')
step(16)
step()
assert 'CORK' in ' '.join(screen()[1:5])
click(*buttons['look'])
pocket('NOTE')
shot('beach2')
action('walk','DOCKS')
action('open','BARREL',expect='LID')
action('close','BARREL',expect='BREATHE')
action('pick','ROD')
action('use','HARBOUR','ROD',expect='BOOT')
double_fire('PRUITT','FORM')
shot('dock2')
# Walk through the tavern door, then sample the SID before the welcome ends.
click(*locations['RUSTY'],'RUSTY')
for _ in range(120):
    if 'WHO DARES' in ' '.join(screen()): break
    step()
else: raise AssertionError(screen())

def voice3():
    data=cmd('io d400')
    return bytes.fromhex(' '.join(data.split('>C:d410')[1].split()[:5]))

step()
registers=voice3()
assert registers[2] in (0x40,0x41) and registers[3:5]==bytes([2,83]),registers
step(16)
step()
assert voice3()[3:5]==bytes([0x29,0x97])
action('talk','HARDTACK')
answer('WHAT')
action('talk','HARDTACK')
answer('CHALLENGE')
answer('NICE HAT')
assert 'GRANDMOTHER' in ' '.join(screen())
locations['DOCKS']=(66,60)
action('walk','DOCKS')
action('walk','BEACH')
action('walk','JUNGLE')
action('give','BARNABY','FORM',expect='FREEZIN')
action('give','BARNABY','BOOT')
action('give','BARNABY','FORM')
action('talk','BARNABY')
answer('DO YOU')
action('walk','BEACH')
locations['DOCKS']=(152,83)
action('walk','DOCKS')
action('walk','CURIOS')
action('give','MR QU','DOUBLOON')
locations['DOCKS']=(14,60)
action('walk','DOCKS')
action('walk','RUSTY')
action('give','PARROT','BISCUIT')
action('talk','HARDTACK')
answer('CHALLENGE')
shot('duel2')
answer('GARDEN')
answer('LAUGH')
answer('RUNNING')
assert 'COMPASS' in ' '.join(screen())
locations['DOCKS']=(66,60)
action('walk','DOCKS')
action('give','PRUITT','SIGNED')
action('walk','BEACH')
action('use','ROWBOAT','CORK')
action('use','PADLOCK','KEY')
action('push','ROWBOAT',expect='YOU ESCAPED')
step(16)
step()
assert 'ESCAPE' in screen()[0]
s.sendall(b'quit\n')
