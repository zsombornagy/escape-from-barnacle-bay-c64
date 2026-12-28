"""Explore gameplay decisions in the actual Ocean ROM and reverse-search for softlocks."""
import sys
from pipeline import world
from pathlib import Path
from functools import lru_cache
from collections import deque, Counter
from itertools import combinations

rom=Path(sys.argv[1] if len(sys.argv)>1 else 'barnacle.crt').read_bytes()
assert rom[:16]==b'C64 CARTRIDGE   ' and rom[23]==5
banks=[rom[i+16:i+8208] for i in range(64,len(rom),8208)]
story=b''.join(banks[10:14])
defines={line.split()[1]:int(line.split()[2]) for line in Path('data/story.h').read_text().splitlines() if line.startswith('#define') and line.split()[2].isdigit()}
def bit(name): return 1<<defines['F_'+name]
items=range(10,10+defines['ITEM_COUNT'])
dictionary=story[defines['DICTIONARY']:defines['DICTIONARY']+256]
spots=list(world.spots)
rooms=[[spots.index(name) for name in world.world[r]] for r in world.rooms]
exits={i for i,spot in enumerate(world.spots.values()) if spot['primary']=='GO'}
island=world.rooms.index('island')
end=len(spots)
game=world.read('game')
give=game['verbs'].index('give')
walk=game['verbs'].index('walk')
mask=sum(1<<i for i in items)
known=[bit('know_c'+str(i)) for i in (1,2,3)]
def word(p): return story[p]+256*story[p+1]
def entry(code): return word(code*2)
def lines(at,start):
    # Same wrapping as engine/text.inc.c. Every option must fit and be clickable.
    if story[at]<32: at+=1
    text=''.join(chr(c) if c<128 else dictionary[2*c-256:2*c-254].decode('ascii')
                 for c in story[at:story.index(0,at)])
    assert text and len(text)<255
    pos,n=start,1
    for part in text.split(' '):
        assert len(part)<=39-start
        if pos+len(part)>39: n+=1;pos=start
        pos+=len(part)+1
    return n

@lru_cache(None)
def decode(pc):
    op=story[pc];p=pc+1
    if op in (0,11):return op,()
    if op==1:
        assert story[p]<9 and lines(word(p+1),1)<=7
        return op,(p+3,)
    if op==2:return op,(1<<story[p],word(p+1),word(p+3))
    if op==3:return op,(1<<story[p],story[p+1],p+2)
    if op==13:p+=3  # question ID and previous answer pointer precede counter
    if op in (4,5,6,13):
        assert (op==13 or story[p]<8) and story[p+1]<defines['SEEN']
        n=story[p+2]
        for j in range(n):assert lines(word(p+3+j*2),1)<=7
        return op,(p+3+2*n,)
    if op in (7,12,14):return op,(story[p],p+1)
    if op==9:return op,(entry(defines['MENUS']+story[p]),)
    assert op in (8,10),(pc,op)
    n=defines['BATTLE_SIZE'] if op==10 else story[p]
    heights=[lines(word(p+1+4*i),2) for i in range(n)]
    if op==10:
        for three in combinations(heights[3:],3):assert sum(heights[:3])+sum(three)<=9
    else:assert n<=8 and sum(heights)<=9
    return op,tuple(word(p+3+4*i) for i in range(n))

# Ignore text-only differences (rotating greetings, random quips, music).
# Their full line lists are still validated for fit above.
def execute(room,state,pc):
    for _ in range(128):
        op,args=decode(pc)
        if op==0:return room,state,0
        if op==11:return WIN
        if op in (8,10):return room,state,pc
        if op==2:pc=args[2 if args[0]&state else 1]
        elif op==3:
            b,v,pc=args
            state=state|b if v else state&~b
        elif op==7:room,pc=args
        else:pc=args[-1]
    raise RuntimeError(f'non-yielding script at {pc}')

@lru_cache(None)
def actions(room,bag,visible):
    active=[i for i in items if bag&(1<<i)]
    assert len(active)<=18
    # Compile identical outcomes only once for this inventory and room.
    calls=Counter()
    if room==island:
        return tuple((entry(obj*defines['STRIDE']+walk),1) for obj in rooms[room])
    for obj in [*rooms[room],*(end+i-10 for i in active)]:
        if obj<end and not (visible>>obj)&1: continue
        base=obj*defines['STRIDE']
        for v in range(9):
            if obj>=end and v==give:continue # Give selects an item
            if obj<end and v==walk and obj not in exits:continue
            calls[entry(base+v)]+=1
        for i in active:
            if obj==end+i-10:continue # Use alone counted above, Give deselects
            for v in (9,9+len(items)):calls[entry(base+v+i-10)]+=1
    return tuple(calls.items())

def available(room,s,menu):
    if menu:
        op,choices=decode(menu)
        # Each of the six decoys can occur in the shuffled set of three.
        # All have the same loss path, and learned replies always appear.
        return [(p,1) for i,p in enumerate(choices) if op==8 or i>=3 or s&known[i]]
    visible=(1<<end)-1
    for obj,b in hidden:
        if s&b:visible &= ~(1<<obj)
    if not s&bit('cocoDown'):visible &= ~(1<<spots.index('NUT'))
    return actions(room,s&mask,visible)

hidden=[(spots.index(name),bit(flag)) for name,flag in (
    ('LOCK','unchained'),('CRAB','crabGone'),('GLASS','bottle'),('TWIG','stick'),
    ('NUT','coco'),('NUT','crabGone'),('POLE','rod'))]
hidden.append((spots.index('GLASS'),1<<(10+game['items'].index('note'))))
WIN=(-1,0,0)
start=execute(0,0,entry(defines['INTRO']))
states=[WIN,start]; ids={WIN:0,start:1}; reverse=[[],[]]
parents=[None,None]
tests=0
for i,node in enumerate(states):
    if not i:continue
    room,s,menu=node
    destinations=set()
    for pc,n in available(*node):
        tests+=n
        dest=execute(room,s,pc)
        if dest==node or dest in destinations:continue
        destinations.add(dest)
        if dest not in ids:
            ids[dest]=len(states)
            states.append(dest); reverse.append([]);parents.append((i,pc))
        reverse[ids[dest]].append(i)
can_win={0}
queue=deque([0])
while queue:
    for predecessor in reverse[queue.popleft()]:
        if predecessor not in can_win:
            queue.append(predecessor);can_win.add(predecessor)
print(f'{tests:,} actions and replies across {len(states)-1:,} reachable states')
dead=set(range(len(states)))-can_win
if dead:
    i=min(dead)
    path=[]
    while parents[i]:
        i,pc=parents[i];path.append(pc)
    raise SystemExit(f'{len(dead)} dead ends. First failing script path: {path[::-1]}')
assert reverse[0] and any(s&bit('won') for _,s,_ in states)
print('Every reachable decision state can reach the ending.')
