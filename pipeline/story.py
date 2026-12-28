"""Assemble the adventure in content/ into data/story.bin and C constants."""
import json
from collections import Counter
from pathlib import Path
from pipeline.world import rooms, targets as hotspots, read

game, actions, scripts = map(read, ('game', 'actions', 'scripts'))
people, items = game['people'], game['items']
assert len(items)<=18 and items[:14]=='stick coconut bottle cork note rod boot coin form sform biscuit key oars compass'.split()
targets = hotspots + ['item/'+item for item in items]
commands = game['verbs'] + [v+' '+item for v in ('give','use') for item in items]
ops = 'stop say test set turn greet random enter menu return bout win music again cue'.split()
cues=['boat budges','tavern','shop','jungle','barnaby jigs','dock','stamp','fog','ship looms','supper']
entries = []
assert set(targets) == actions.keys()
for name in targets:
    row = actions[name]
    assert row.keys() <= set(commands) | {'give *','use *'}, name
    for cmd in commands:
        # Only item combinations can fall back to a wildcard.
        key = cmd if cmd in row or ' ' not in cmd else cmd.split()[0]+' *'
        entries.append(row[key])
intro = len(entries)
entries.append(game['intro'])
entries.extend(game['conversations'].get(p) for p in people)
rom = bytearray(len(entries)*2)
# A token in $80..$ff expands to two literal ASCII characters. Keep the
# dictionary in the story itself so the ROM checker reads the same bytes.
def strings(value):
    if isinstance(value,str):
        yield value.replace('é','e').upper()
    if isinstance(value,list):
        for part in value:
            yield from strings(part)

pairs=Counter()
for line in sorted(set(strings(list(scripts.values())))):
    for i in range(len(line)-1):
        pairs[line[i:i+2]]+=1
tokens={pair:128+i for i,(pair,_) in enumerate(pairs.most_common(128))}
pair_list=list(tokens)
dictionary=''.join(pair_list).encode('ascii')
assert len(dictionary)==256
dictionary_at=len(rom)
rom.extend(dictionary)
strangers={name:game['cast'][name]['name'].split()[-1] for name in people if 'stranger' in game['cast'][name]}
assert set(strangers)<=set(people[1:6])
flags, counters, questions, pool, offsets = {}, {}, {}, {}, {}

def word(n):
    return n.to_bytes(2, 'little')

def store(data):
    data = bytes(data)
    if data not in pool:
        pool[data] = len(rom)
        rom.extend(data)
    return word(pool[data])

def text(line):
    line=line.replace('é','e')
    assert line.isascii() and line.isprintable() and 0 < len(line) < 255, line
    # Match the web speech hook before uppercasing loses case distinctions.
    mask=sum(1<<(people.index(name)-1) for name,last in strangers.items() if last in line)
    encoded=bytearray([mask]) if mask else bytearray()
    line=line.upper()
    i=0
    while i<len(line):
        token=tokens.get(line[i:i+2])
        encoded.append(token if token else ord(line[i]))
        i+=2 if token else 1
    decoded=''.join(pair_list[c-128] if c>=128 else chr(c) for c in encoded[bool(mask):])
    assert decoded==line
    return store(bytes(encoded)+b'\0')

def slot(name):
    kind, key = name.split(':')
    if kind == 'has':
        return 10 + items.index(key)
    assert kind == 'flag'
    return flags.setdefault(key, 10+len(items)+len(flags))

def sequence(key, lines):
    idx = counters.setdefault(key,len(counters))
    assert 0 < len(lines) < 256
    return bytes([idx,len(lines)]) + b''.join(map(text,lines))

battle_sizes=set()
# Only the menu has a nine-row limit. Keep the spoken lines intact.
battle_labels = {
    'Well, I once peeled forty onions without crying!': 'I peeled 40 onions without crying!',
    "That's nothing. You should see my soufflé.": 'You should see my soufflé.',
}

def assemble(name):
    if name in offsets:
        return offsets[name]
    code = bytearray()
    script = scripts[name]
    for i,(op,*args) in enumerate(script):
        code.append(ops.index(op))
        if op == 'say':
            who,line = args
            code.append(people.index(who))
            code.extend(text(line))
        elif op == 'test':
            key,no,yes = args
            code.append(slot(key))
            code.extend(assemble(no)+assemble(yes))
        elif op == 'set':
            key,value = args
            code.extend([slot(key),int(value)])
        elif op in ('turn','random','greet'):
            who,key,lines = args
            code.append(people.index(who))
            code.extend(sequence(key,lines))
        elif op == 'again':
            who,label,*override = args
            # Remember the first answer, since it can change later in the story.
            say,speaker,line = script[i+1]
            assert say == 'say' and speaker == who
            key = (who,label)
            code.extend([people.index(who),questions.setdefault(key,len(questions))])
            code.extend(text(line))
            lines = override[0] if override else game['cast'][who]['again']
            code.extend(sequence(key if override else 'again/'+who,lines))
        elif op in ('menu','bout'):
            choices = args[-1]
            if op=='bout': battle_sizes.add(len(choices))
            code.append(len(choices) if op=='menu' else args[0])
            for label,branch in choices:
                if op=='bout': label=battle_labels.get(label,label)
                code.extend(text(label)+assemble(branch))
        elif op == 'enter':
            code.append(rooms.index(args[0]))
        elif op == 'return':
            code.append(people.index(args[0]))
        elif op == 'cue':
            code.append(cues.index(args[0]))
        elif op == 'music':
            code.append(args[0])
        else:
            assert op == 'win'
    code.append(0)
    offsets[name] = store(code)
    return offsets[name]

for i,name in enumerate(entries):
    if name:
        rom[2*i:2*i+2] = assemble(name)
assert scripts.keys() == offsets.keys(), scripts.keys()-offsets.keys()
print(len(rom),'script bytes,',len(counters),'sequences,',len(flags),'flags')
assert len(rom) <= 4*8192
battle_size, = battle_sizes
assert 6 <= battle_size <= 64
constants = dict(BATTLE_SIZE=battle_size,DICTIONARY=dictionary_at,ITEM_COUNT=len(items),STRIDE=len(commands),INTRO=intro,MENUS=intro+1,SEEN=len(counters),
                 STATES=10+len(items)+len(flags),QUESTIONS=len(questions))
constants.update({'F_'+k.replace('-','_'):v for k,v in flags.items()})
constants.update({'OP_'+op.upper():i for i,op in enumerate(ops)})
constants.update({'CUE_'+cue.upper().replace(' ','_'):i for i,cue in enumerate(cues)})
constants.update({k:json.dumps(v) for k,v in game['cards'].items()})
inventory = read('items')
assert set(items) == inventory.keys()
for key,obj in inventory.items():
    assert 0 < len(obj['label']) <= (18 if key in ('form','sform') else 8),key
constants['ITEM_LABELS'] = ','.join(json.dumps(inventory[k]['label']) for k in items)
constants['STRANGERS'] = ','.join(json.dumps(game['cast'][p].get('stranger','')) for p in people)
constants['CAST_NAMES'] = ','.join(json.dumps(game['cast'][p]['name']) for p in people)
Path('data/story.h').write_text('/* Generated by story.py */\n'+''.join(
    f'#define {k} {v}\n' for k,v in constants.items()))
Path('data/story.bin').write_bytes(rom)
