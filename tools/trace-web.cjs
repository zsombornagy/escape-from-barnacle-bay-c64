// Compile the supplied web scripts offline. Re-run a handler whenever it reads
// an unknown flag, inventory slot or battle choice, exploring each continuation.
const fs=require('node:fs'), assert=require('node:assert/strict');
const root=process.argv[2]+'/js/';
const world=JSON.parse(fs.readFileSync(process.argv[3]+'/world.json'));
const read=p=>fs.readFileSync(root+p+'.js','utf8');
const rooms=['beach','dock','tavern','shop','jungle','island'];
const people=['fennimore','barnaby','hardtack','pruitt','quibble','molly','parrot','seagull'];
const ending=fs.existsSync(root+'game/ending.js');
if(ending)people.push('sailor');
const items=JSON.parse(fs.readFileSync(process.argv[3]+'/game.json')).items;
const verbs='give pick use open look push close talk walk'.split(' ');
const menus={}, scripts={}, ids=new Map(), actionsByTarget={}, conversations={};
const slot=id=>{assert(items.includes(id));return 'has:'+id};
const flag=k=>'flag:'+k;
function store(data){
    const key=JSON.stringify(data);
    if(!ids.has(key)){
        const id='s'+ids.size;
        scripts[id]=data;
        ids.set(key,id);
    }
    return ids.get(key);
}
let asking;
let stream,state,current,round;
class Branch{constructor(key){this.key=key}}
function value(key){
    if(!(key in state))throw new Branch(key);
    return state[key];
}
function set(key,v){
    state[key]=!!v;
    stream.push(['set',key,!!v]);
}
const flags=new Proxy({},{
    get:(_,k)=>value(flag(k)),
    set:(_,k,v)=>{if(k!=='boatT')set(flag(k),v);return true}
});
function say(who,t){
    assert(people.includes(who),who);
    if(asking && who!=='fennimore'){
        const [label,override]=asking;
        asking=null;
        const again=override??CAST[who].again;
        if(again && typeof t==='string'){
            const line=['again',who,label];
            if(override!=null)line.push(typeof again==='string'?[again]:again);
            stream.push(line);
        }
    }
    if(typeof t==='string')stream.push(['say',who,t]);
    else stream.push([t.op,who,t.key,t.list]);
}
function rotate(op,key,list){return {op,key,list}}
const CAST={},ROOMS={},ITEMS={};
const env={
    CAST,ROOMS,ITEMS,state:{seen:flags},hero:{},Sound:{sfx(){}},async wait(){},async pose(){},async unpose(){},async hop(){},async animate(){},gesture:(_,fn)=>fn(),finish(){stream.push(['win'])},
    defineCharacter:(k,c)=>CAST[k]=c,defineRoom:(k,r)=>ROOMS[k]=r,defineItem:(k,i)=>ITEMS[k]=i,
    has:id=>value(slot(id)),flags:()=>flags,take:id=>set(slot(id),1),drop:id=>set(slot(id),0),
    say,heroSays:t=>say('fennimore',t),oneOf:list=>({op:'random',key:null,list}),
    inTurn:(k,list)=>typeof list[0]==='function'?()=>{const t=value(flag('shelfTurn'));set(flag('shelfTurn'),!t);return list[+t]();}:rotate('turn',k,list),greet:(who,k,list)=>{if(k==='hi-quibble')set(flag(k),true);say(who,rotate('greet',k,list))},
    conversation:async(options,greeting)=>{
        menus[current]=options;
        await greeting();
        stream.push(['return',people[current]]);
    },
    goTo:async room=>{stream.push(['enter',room]);await ROOMS[room].onEnter?.()},
    // The cartridge filters learned replies and shuffles three lame
    // answers at runtime. Trace every possible answer here, including losses.
    shuffle:list=>list,choose:list=>{assert.equal(list.length,replies.length);return value('battle'+round++)},
    music:on=>stream?.push(['music',on])
};
const actions=read('engine/actions').split('function respond')[1].split('function act(')[0];
const duel=read('game/boast-battle')
    // Branch probes exit early. Run the battle cleanup only on actual returns.
    .replace('try{await duel();}finally{dueling=false;}','await duel();dueling=false;')
    .replace(".filter(k=>flags()['know_'+k])","").replace('.slice(0,3)','')
    .replaceAll('dueling=true;','dueling=true;music(1);')
    .replaceAll('dueling=false;','dueling=false;music(0);');
// Run the ending itself so subsequent dialogue edits are picked up. Keep
// room changes and gestures as cues for the cartridge's scene player.
const finale=ending?read('game/ending')
    .replace('state.room=id;', "cue(id);")
    .replace("state.room='sea';","cue('fog');")
    .replace("state.room='beach';","cue('supper');"):'';
Object.assign(env,{
    WALK_SPEED:1,walkTo(){},holdLadle(){},FINALE_CHORD:1,
    cue:name=>stream.push(['cue',name]),
    async animate(name){
        if(['boat budges','barnaby jigs','stamp','ship looms'].includes(name))env.cue(name);
    }
});
const sources=['let fade;',finale];
sources.push(...people.map(p=>read('game/cast/'+p)),read('game/items'),read('game/replies'),
    read('game/rooms/dock/fishing'),...rooms.map(r=>read('game/rooms/'+r+'/room')),read('game/setup'),duel,
    'function respond'+actions,'return {perform,performOnItem,GAME,COMEBACK,LAME};');
// Execute only trusted game code. The stand-ins above suppress rendering, not access to Node.
const web=new Function(...Object.keys(env),'let GAME;\n'+sources.join('\n'))(...Object.values(env));
const replies=[...Object.values(web.COMEBACK),...web.LAME];
async function compile(fn,inputs={},previous=[]){
    const skip=previous.length;
    state={...inputs};stream=[];round=0;asking=null;
    let options;
    try{options=await fn()}
    catch(e){
        if(!(e instanceof Branch))throw e;
        assert.deepEqual(stream.slice(0,skip),previous);
        const prefix=stream.slice(skip),past=stream;
        const branch=v=>compile(fn,{...inputs,[e.key]:v},past);
        if(!e.key.startsWith('battle')){
            return store([...prefix,['test',e.key,await branch(false),await branch(true)]]);
        }
        const choices=[];
        for(let i=0;i<replies.length;i++)choices.push([replies[i],await branch(i)]);
        return store([...prefix,['bout',Number(e.key.at(-1)),choices]]);
    }
    assert.deepEqual(stream.slice(0,skip),previous);
    const data=stream.slice(skip);
    if(Array.isArray(options)){
        const choices=[];
        for(const [label,script,again] of options){
            const entry=await compile(async()=>{
                say('fennimore',label);
                if(script){asking=[label,again];if(await script()!=='over')stream.push(['return',people[current]])}
            });
            choices.push([label,entry]);
        }
        data.push(["menu",choices]);
    }
    return store(data);
}
// Mirror narrationText() in engine/game.js. The .how paragraphs describe
// browser controls and are excluded by the web narrator too.
function cardText(){
    const html=fs.readFileSync(root+'../index.html','utf8');
    const lines={};
    function define(key,s){
        const ascii=s.replace(/<\/?i>/g,'').replaceAll('&mdash;','-').trim();
        assert(/^[ -~]+$/.test(ascii) && !ascii.includes('&'),ascii);
        lines[key]=ascii;
    }
    for(const id of ['end']){
        const panel=html.split('id="'+id+'"')[1].split('</div>')[0];
        const paragraphs=[...panel.matchAll(/<p>(.*?)<\/p>/gs)];
        if(ending){
            define('END_TAIL',panel.match(/<h1>(.*?)<\/h1>/)[1]);
            continue;
        }
        assert.equal(paragraphs.length,2);
        paragraphs.forEach((m,i)=>define(id.toUpperCase()+'_P'+(i+1),m[1]));
        define('END_TAIL','The end... or is it?');
    }
    return lines;
}
async function target(name,fn){
    const a=actionsByTarget[name] ||= {};
    for(const v of verbs)a[v]=await compile(()=>fn(v,null));
    for(const v of ['give','use'])for(const it of items)a[v+' '+it]=await compile(()=>fn(v,it));
}
async function main(){
    assert(items.every(id=>ITEMS[id]),'An item was removed or renamed');
    items.push(...Object.keys(ITEMS).filter(id=>!items.includes(id)));
    for(const room of rooms){
        const spots=ROOMS[room].hotspots;
        env.state.room=room;
        for(const {target:key} of Object.values(world[room])){
            const h=spots.find(s=>room+'/'+s.name===key);
            assert(h,'Missing web target '+key);
            current=people.indexOf(h.person);
            const name=room+'/'+h.name;

            await target(name,(v,it)=>web.perform(v,h,it));
        }
    }
    for(const id of items)await target('item/'+id,(v,it)=>web.performOnItem(!it&&(v==='walk'||v==='give')?'look':v,id,it));
    const intro=await compile(web.GAME.intro);
    for(const id of Object.keys(menus)){
        current=Number(id);
        conversations[people[id]]=await compile(()=>menus[id]().filter(Boolean));
    }
    const save=(file,obj)=>fs.writeFileSync('content/'+file+'.json',JSON.stringify(obj,null,2)+'\n');
    save('game',{verbs,items,people,cast:CAST,cards:cardText(),intro,conversations});
    save('items',ITEMS);
    save('actions',actionsByTarget);
    save('scripts',scripts);

}
main().catch(e=>{console.error(e);process.exitCode=1});
