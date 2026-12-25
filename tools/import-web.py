"""Review a trusted web revision, merging only story data and inventory definitions."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT/'content'
FILES = ('game','items','scripts','actions')

def read(directory):
    return {f:json.loads((directory/(f+'.json')).read_text()) for f in FILES}

def trace(repo, rev, tmp):
    def git(*args):
        return subprocess.check_output(['git','-C',repo,*args])
    sha = git('rev-parse','--verify','--end-of-options',rev+'^{commit}').decode().strip()
    folder = tmp/sha
    if not folder.exists():
        (folder/'content').mkdir(parents=True)
        for file in git('ls-tree','-r','--name-only',sha,'js/game','js/engine','js/version.js','index.html').decode().splitlines():
            dest=folder/file
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(git('show',sha+':'+file))
        subprocess.run(['node',ROOT/'tools/trace-web.cjs',folder,CONTENT],cwd=folder,check=True)
    data = read(folder/'content')
    version=re.search(r"VERSION\s*=\s*['\"]([^'\"]+)",(folder/'js/version.js').read_text())[1]
    data['game']['source']=f'escape-from-barnacle-bay {version} ({sha})'
    data['items']={k:{field:v[field] for field in ('name','icon')} for k,v in data['items'].items()}
    return data

def edges(code, resolve):
    """Only these operands refer to other scripts. 'return' points to a speaker."""
    result=[]
    for op,*args in code:
        if op=='test':
            args[1:]=map(resolve,args[1:])
        if op in ('menu','bout'):
            args[-1]=[[label,resolve(dest)] for label,dest in args[-1]]
        result.append([op,*args])
    return result

def expand(data):
    def script(ref):
        return edges(data['scripts'][ref],script)
    g=data['game']
    entries={'intro':script(g['intro'])}
    for name,ref in g['conversations'].items():
        entries['talk/'+name]=script(ref)
    for name,row in data['actions'].items():
        for cmd in g['verbs']+[v+' '+k for v in ('give','use') for k in g['items']]:
            ref=row[cmd] if cmd in row else row[cmd.split()[0]+' *']
            entries[name+': '+cmd]=script(ref)
    return entries

def merge(old,local,new,keep):
    before,here,after=map(expand,(old,local,new))
    conflicts=[]
    def select(key,a,b,c):
        if a==c or key in keep:
            return b
        if b!=a and b!=c:
            conflicts.append(key)
        return c
    changes=[k for k in after if after[k]!=before.get(k)]
    print(new['game']['source'])
    print(len(changes),'changed or added interactions (including new item combinations)')
    for key in changes:
        if key in before or key.startswith('talk/'):
            print(' ',key)
    if before.keys()-after.keys():
        raise SystemExit('Removed interactions need a manual port')
    merged={k:select(k,before.get(k),here.get(k),v) for k,v in after.items()}
    if None in merged.values() or keep-set(changes):
        raise SystemExit('--keep requires an existing changed interaction')
    game=local['game'].copy()
    for field in ('cast','cards','items','people','verbs','source'):
        game[field]=select(field,old['game'][field],game[field],new['game'][field])
    items={}
    for k in game['items']:
        obj=local['items'].get(k,{})
        items[k]={f:select(k+'/'+f,old['items'].get(k,{}).get(f),obj.get(f),v)
                  for f,v in new['items'][k].items()}
        items[k]['label']=obj.get('label',k)
    if conflicts:
        raise SystemExit('Both versions edited '+', '.join(conflicts)+'. Resolve before applying.')
    scripts={}
    ids={}
    def intern(code):
        value=edges(code,intern)
        key=json.dumps(value)
        if key not in ids:
            ids[key]='s'+str(len(ids))
            scripts[ids[key]]=value
        return ids[key]
    actions={}
    for target in new['actions']:
        row={cmd:intern(merged[target+': '+cmd]) for cmd in new['actions'][target]}
        for v in ('give','use'):
            counts=Counter(row[v+' '+k] for k in game['items'])
            common=counts.most_common(1)[0][0]
            row[v+' *']=common
            for k in game['items']:
                if row[v+' '+k]==common:
                    del row[v+' '+k]
        actions[target]=row
    game['intro']=intern(merged['intro'])
    game['conversations']={k:intern(merged['talk/'+k]) for k in new['game']['conversations']}
    result=dict(game=game,items=items,scripts=scripts,actions=actions)
    assert expand(result)==merged
    print(len(items),'items,',len(scripts),'scripts')
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo',type=Path,help='Trusted local web Git repository')
    parser.add_argument('revision',help='Commit, tag or remote tracking branch')
    parser.add_argument('--keep',action='append',default=[],help='Keep an existing C64 interaction by report key')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--apply',action='store_true',help='Write the four merged files into content/')
    mode.add_argument('--out',type=Path,help='Write a candidate to a new directory')
    args=parser.parse_args()
    local=read(CONTENT)
    base=re.search(r'\(([0-9a-f]{40})\)$',local['game']['source'])[1]
    with TemporaryDirectory() as temp:
        old,new=(trace(args.repo,ref,Path(temp)) for ref in (base,args.revision))
        result=merge(old,local,new,set(args.keep))
    if args.out:
        args.out.mkdir(parents=True)
    if args.apply or args.out:
        for key,value in result.items():
            if args.apply and value==local[key]:
                continue
            ((args.out or CONTENT)/(key+'.json')).write_text(json.dumps(value,indent=2)+'\n')

if __name__=='__main__':
    main()
