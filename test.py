"""Drive the compiled PRG via VICE's text monitor, injecting port 2 reads."""
import re
import socket
from pathlib import Path

prg = Path('barnacle.prg').read_bytes()
pc = prg.index(bytes.fromhex('ad00dc49ff'))+2047+3
s = socket.create_connection(('127.0.0.1',6522),timeout=5)
s.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)

def cmd(c):
    s.sendall((c+'\n').encode())
    data=b''
    while (c=='x' and b'Stop on' not in data) or not re.search(rb'\(C:\$....\) $',data):
        chunk=s.recv(8192)
        assert chunk
        data+=chunk
    return data.decode('latin1')

def step(key=0):
    if key:
        cmd(f'r a = ${255-key:02x}')
    assert 'Stop on' in cmd('x')

def screen():
    data=cmd('m c230 c3e7')
    cells=[]
    for row in data.splitlines():
        if row.startswith('>C:'):
            cells.extend(bytes.fromhex(row[9:60]))
    assert len(cells)==440,(len(cells),data[:120])
    return [''.join(chr(c+64 if c<32 else c) for c in cells[i:i+40]).strip()
            for i in range(0,440,40)]

def press(key):
    step(key)
    step()
    return screen()

def select(target,action,expect=''):
    view=screen()
    for _ in range(15):
        if target in view[0]: break
        view=press(8)
    else: raise AssertionError((target,view))
    for _ in range(18):
        if action in ' '.join(view[2].split()): break
        view=press(2)
    else: raise AssertionError((action,view))
    view=press(16)
    print(target,action,' '.join(view[5:8]))
    assert expect in ' '.join(view),view

cmd('delete')
cmd(f'break {pc:04x}')
step()
step()
assert 'ESCAPE' in screen()[1]
press(16)
select('ROWBOAT','PUSH','HOLE')
select('DRIFTWOOD','PICK')
select('PALM','USE STICK')
select('COCONUT','PICK')
select('CRAB','USE COCONUT')
select('BOTTLE','PICK')
select('PALM','OPEN BOTTLE')
select('PALM','READ NOTE')
select('DOCKS','WALK')
select('FISHING','PICK')
select('HARBOUR','USE ROD')
select('PRUITT','TALK')
select('ANCHOR','WALK')
select('HARDTACK','TALK')
select('HARDTACK','BOAST')
select('BOAST','NICE HAT','GRANDMOTHER')
select('DOCKS','WALK')
select('BEACH','WALK')
select('JUNGLE','WALK')
select('BARNABY','GIVE FORM','FREEZIN')
select('BARNABY','GIVE BOOT')
select('BARNABY','GIVE FORM')
select('BARNABY','ASK')
select('BEACH','WALK')
select('DOCKS','WALK')
select('CURIOS','WALK')
select('MR QU','GIVE DOUBLOON')
select('DOCKS','WALK')
select('ANCHOR','WALK')
select('PARROT','GIVE BISCUIT')
select('HARDTACK','BOAST')
select('BOAST','GARDEN')
select('BOAST','LAUGH')
select('BOAST','RUNNING','COMPASS')
select('DOCKS','WALK')
select('PRUITT','GIVE SIGNED')
select('BEACH','WALK')
select('ROWBOAT','USE CORK')
select('PADLOCK','USE KEY')
select('ROWBOAT','PUSH','YOU ESCAPED')
assert 'PLAY' in press(16)[10]
assert 'PADLOCK' in press(16)[0]
cmd('delete')
s.sendall(b'x\n')
