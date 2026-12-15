// Compile the supplied web scripts offline. Re-run a handler whenever it reads
// an unknown flag, inventory slot or battle choice, exploring each continuation.
const fs=require('node:fs'), assert=require('node:assert/strict');
const root='_inbox/escape-from-barnacle-bay/js/';
const read=p=>fs.readFileSync(root+p+'.js','utf8');
const rooms=['beach','dock','tavern','shop','jungle'];
const people=['fennimore','barnaby','hardtack','pruitt','quibble','molly','parrot','seagull'];
const items='stick coconut bottle cork note rod boot coin form sform biscuit key oars compass'.split(' ');
const verbs='give pick use open look push close talk walk'.split(' ');
// Hotspot order in game.c, independent of the painter's order in the web game.
const order=[[4,3,0,5,6,7,1,8,2,9],[7,1,2,0,5,3,4,6],[6,0,5,4,1,2,3,7],
             [0,4,2,3,5,6,1],[3,2,0,1]];
const flagsList=[], counters=[], menus={}, blobs=new Map();
const slot=id=>{assert(items.includes(id));return 10+items.indexOf(id)};
function index(list,k){if(!list.includes(k))list.push(k);return list.indexOf(k)}
const flag=k=>24+index(flagsList,k);
const word=n=>[n&255,n>>8];
const ops=['STOP','SAY','TEST','SET','TURN','GREET','RANDOM','ENTER','MENU','RETURN','BOUT','WIN','MUSIC'];
const [STOP,SAY,TEST,SET,TURN,GREET,RANDOM,ENTER,MENU,RETURN,BOUT,WIN,MUSIC]=ops.map((_,i)=>i);
const stride=verbs.length+2*items.length, objects=order.flat().length+items.length;
const intro=objects*stride, menuBase=intro+1;
const out=Buffer.alloc(49152);
let size=(menuBase+people.length)*2;
function store(bytes){
    const b=Buffer.from(bytes),key=b.toString('hex');
    if(blobs.has(key))return blobs.get(key);
    const p=size;
    size+=b.length;
    assert(size<=out.length,'Dialogue banks full');
    b.copy(out,p);blobs.set(key,p);
    return p;
}
function text(s){
    assert(typeof s==='string' && s.length<255 && /^[ -~]+$/.test(s),s);
    return store([...Buffer.from(s.toUpperCase()),0]);
}
let stream,state,current,round;
class Branch{constructor(key){this.key=key}}
function value(key){
    if(!(key in state))throw new Branch(key);
    return state[key];
}
function set(key,v){
    state[key]=!!v;
    stream.push(SET,key,+!!v);
}
const flags=new Proxy({},{
    get:(_,k)=>value(flag(k)),
    set:(_,k,v)=>{if(k!=='boatT')set(flag(k),v);return true}
});
function say(who,t){
    const id=people.indexOf(who);assert(id>=0,who);
    if(typeof t==='string')stream.push(SAY,id,...word(text(t)));
    else stream.push(t.op,id,t.key,t.list.length,...t.list.flatMap(s=>word(text(s))));
}
function rotate(op,key,list){return {op,key:index(counters,key),list}}
const CAST={},ROOMS={},ITEMS={};
const env={
    CAST,ROOMS,ITEMS,state:{},hero:{},Sound:{sfx(){}},wait(){},finish(){stream.push(WIN)},
    defineCharacter:(k,c)=>CAST[k]=c,defineRoom:(k,r)=>ROOMS[k]=r,defineItem:(k,i)=>ITEMS[k]=i,
    has:id=>value(slot(id)),flags:()=>flags,take:id=>set(slot(id),1),drop:id=>set(slot(id),0),
    say,heroSays:t=>say('fennimore',t),oneOf:list=>({op:RANDOM,key:0,list}),
    inTurn:(k,list)=>rotate(TURN,k,list),greet:(who,k,list)=>say(who,rotate(GREET,k,list)),
    conversation:async(options,greeting)=>{
        menus[current]=options;
        await greeting();
        stream.push(RETURN,current);
    },
    goTo:async room=>{stream.push(ENTER,rooms.indexOf(room));await ROOMS[room].onEnter?.()},
    // The cartridge filters learned replies and shuffles three of five lame
    // answers at runtime. Trace every possible answer here, including losses.
    shuffle:list=>list,choose:list=>{assert.equal(list.length,8);return value('battle'+round++)},
    music:on=>stream?.push(MUSIC,on)
};
const actions=read('engine/actions').split('function respond')[1].split('function act(')[0];
const duel=read('game/boast-battle')
    // Branch probes exit early. Run the battle cleanup only on actual returns.
    .replace('try{await duel();}finally{dueling=false;}','await duel();dueling=false;')
    .replace(".filter(k=>flags()['know_'+k])","").replace('.slice(0,3)','')
    .replaceAll('dueling=true;','dueling=true;music(1);')
    .replaceAll('dueling=false;','dueling=false;music(0);');
const sources=[...people.map(p=>read('game/cast/'+p)),read('game/items'),read('game/replies'),
    ...rooms.map(r=>read('game/rooms/'+r+'/room')),read('game/setup'),duel,
    'function respond'+actions,'return {perform,performOnItem,GAME,COMEBACK,LAME};'];
const web=new Function(...Object.keys(env),'let GAME;\n'+sources.join('\n'))(...Object.values(env));
const replies=[...Object.values(web.COMEBACK),...web.LAME];
async function compile(fn,inputs={},previous=[]){
    const skip=previous.length;
    state={...inputs};stream=[];round=0;
    let options;
    try{options=await fn()}
    catch(e){
        if(!(e instanceof Branch))throw e;
        assert.deepEqual(stream.slice(0,skip),previous);
        const prefix=stream.slice(skip),past=stream;
        const branch=v=>compile(fn,{...inputs,[e.key]:v},past);
        if(typeof e.key==='number'){
            const no=await branch(false),yes=await branch(true);
            return store([...prefix,TEST,e.key,...word(no),...word(yes)]);
        }
        const data=[...prefix,BOUT,Number(e.key.at(-1))];
        for(let i=0;i<8;i++)data.push(...word(text(replies[i])),...word(await branch(i)));
        return store(data);
    }
    assert.deepEqual(stream.slice(0,skip),previous);
    const data=stream.slice(skip);
    if(Array.isArray(options)){
        data.push(MENU,options.length);
        for(const [label,script] of options){
            const entry=await compile(async()=>{
                say('fennimore',label);
                if(script){await script();stream.push(RETURN,current)}
            });
            data.push(...word(text(label)),...word(entry));
        }
    }
    return store([...data,STOP]);
}
async function entry(i,fn){out.writeUInt16LE(await compile(fn),i*2)}
// Mirror narrationText() in engine/game.js. The .how paragraphs describe
// browser controls and are excluded by the web narrator too.
function cardText(){
    const html=fs.readFileSync(root+'../index.html','utf8');
    const lines=[];
    function define(key,s){
        const ascii=s.replace(/<\/?i>/g,'').replaceAll('&mdash;','-').trim();
        assert(/^[ -~]+$/.test(ascii) && !ascii.includes('&'),ascii);
        lines.push('#define '+key+' '+JSON.stringify(ascii));
    }
    for(const id of ['title','end']){
        const panel=html.split('id="'+id+'"')[1].split('</div>')[0];
        const paragraphs=[...panel.matchAll(/<p>(.*?)<\/p>/gs)];
        assert.equal(paragraphs.length,2);
        paragraphs.forEach((m,i)=>define(id.toUpperCase()+'_P'+(i+1),m[1]));
        if(id==='end')define('END_TAIL',panel.match(/data-narration-end="([^"]+)"/)[1]);
        else define('TITLE_SUB',panel.match(/<h2>(.*?)<\/h2>/)[1]);
    }
    lines.push('#define CAST_NAMES '+people.map(id=>JSON.stringify(CAST[id].name)).join(','));
    return lines.join('\n')+'\n';
}
async function main(){
    let i=0;
    for(const [r,indices] of order.entries()){
        const room=rooms[r],spots=ROOMS[room].hotspots;
        assert.equal(indices.length,spots.length);
        env.state.room=room;
        for(const j of indices){
            const h=spots[j];
            current=people.indexOf(h.person);
            for(const v of verbs)await entry(i++,()=>web.perform(v,h,null));
            for(const v of ['give','use'])for(const it of items)await entry(i++,()=>web.perform(v,h,it));
        }
    }
    for(const id of items){
        for(const v of verbs)await entry(i++,()=>web.performOnItem(v==='walk'||v==='give'?'look':v,id,null));
        for(const v of ['give','use'])for(const it of items)await entry(i++,()=>web.performOnItem(v,id,it));
    }
    assert.equal(i,intro);
    await entry(intro,web.GAME.intro);
    for(const id of Object.keys(menus)){
        current=Number(id);
        await entry(menuBase+current,()=>menus[id]().filter(Boolean));
    }
    assert.equal(Object.keys(menus).length,5);
    fs.writeFileSync('data/story.bin',out.subarray(0,size));
    const constants={STRIDE:stride,INTRO:intro,MENUS:menuBase,SEEN:counters.length,STATES:24+flagsList.length};
    flagsList.forEach((f,i)=>constants['F_'+f]=24+i);
    ops.forEach((op,i)=>constants['OP_'+op]=i);
    fs.writeFileSync('data/story.h','/* Generated by story.js */\n'+Object.entries(constants).map(([k,v])=>'#define '+k+' '+v+'\n').join('')+cardText());
    console.log(size,'bytes,',counters.length,'rotating sequences,',flagsList.length,'flags');
}
main().catch(e=>{console.error(e);process.exitCode=1});
