// Each row contains rest, open and blink at the native 320 × 120 resolution.
const revision = new URL(import.meta.url).search;
const cast = {
  hardtack: ['Hardtack', 50, 40, 'A', ['Earlier','Swept moustache','High feather','Pointed nose','Trim beard','Current','Split beard']],
  molly: ['Molly', 239, 32, 'A', ['Current','Loose curls','Side fringe','Low knot']],
  quibble: ['Quibble', 201, 36, 'A', ['Earlier','Swept hair','Current','Full moustache']],
  barnaby: ['Barnaby', 153, 43, 'A', ['Earlier','Long beard','Current','Rounded beard']],
  fennimore: ['Fennimore', 88, 59, 'B', ['Earlier','Swept hair','Raised brow','Previous','Tilted hat','Short curls','Soft hat','Swept brim','Narrow hat','Arched brow','Round nose','Sideburns','Web silhouette','Fine brow','Copper detail','Warm skin','Shaded profile','Short nose','Tapered chin','Shorter face','Current']],
  pruitt: ['Pruitt', 234, 39, 'B', ['Earlier','Low cap','High cap','Short brim','Current','Tilted cap']]
};
const trial = document.querySelector('#scenes');
const scene = trial.querySelector('#scene').getContext('2d');
const closeup = trial.querySelector('#windowView').getContext('2d');
const controls = trial.querySelectorAll('#expressions button');
const images = {};
const selected = {};
const params = new URLSearchParams(location.search);
let active, expression = 0, speech;
const letter = (key,n) => String.fromCharCode(cast[key][3].charCodeAt(0)+n);
const comparison=trial.querySelector('#nose');
const hideChef=comparison.querySelector('#hideChef');
const backgrounds=comparison.querySelectorAll('#backdrops button');
const profiles=new Image();
let backdrop=0;
function compare() {
  backgrounds.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===backdrop)));
  if (!profiles.naturalWidth || comparison.hidden) return;
  const hidden=hideChef.getAttribute('aria-pressed')==='true';
  comparison.querySelectorAll('canvas').forEach((canvas,i)=>{
    const col=hidden?4:2*expression+i;
    canvas.getContext('2d').drawImage(profiles,col*32,backdrop*28,32,28,0,0,32,28);
  });
}
backgrounds.forEach((button,i)=>button.onclick=()=>{ backdrop=i; compare(); });
hideChef.onclick=()=>{
  const hide=hideChef.getAttribute('aria-pressed')!=='true';
  hideChef.setAttribute('aria-pressed',String(hide));
  hideChef.textContent=hide?'Show Fennimore':'Hide Fennimore';
  compare();
};
profiles.onload=compare;
profiles.src='profile-scene.png'+revision;
function draw() {
  compare();
  const img = images[active];
  if (!img?.naturalWidth) return;
  const [,x,y] = cast[active];
  scene.drawImage(img,expression*320,selected[active]*120,320,120,0,0,320,120);
  // The two tavern portraits occupy disjoint groups of bitmap cells.
  const other = {hardtack:'molly',molly:'hardtack'}[active];
  if (other && images[other].naturalWidth) {
    const [,u,v] = cast[other];
    scene.drawImage(images[other],u,v+120*selected[other],48,36,u,v,48,36);
  }
  closeup.drawImage(scene.canvas,x,y,48,36,0,0,48,36);
}
function choose(n) {
  selected[active]=n;
  const labels=cast[active][4];
  trial.querySelectorAll('#profiles button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===n)));
  trial.querySelector('#profileName').textContent=letter(active,n)+' · '+labels[n];
  if (labels[n]==='Current') params.delete(active);
  else params.set(active,letter(active,n));
  const query=params.toString();
  history.replaceState(null,'',location.pathname+(query?'?'+query:'')+'#'+active);
  draw();
}
function expressionMode(index) {
  clearTimeout(speech);
  controls.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
  if (index<3) {
    expression=[0,2,1][index];
    return draw();
  }
  let frame=0;
  function speak() {
    expression=frame%2 ? 0 : 1;
    draw();
    frame=(frame+1)%14;
    speech=setTimeout(speak,120+(frame===6 ? 240 : frame===0 ? 720 : 0));
  }
  speak();
}
function selectActor(key) {
  active=key;
  comparison.hidden=key!=='fennimore';
  const [name,,,,labels]=cast[key];
  trial.querySelectorAll('#actors button').forEach(b=>b.setAttribute('aria-pressed',String(b.value===key)));
  const web=trial.querySelector('img');
  web.src=key+'-web.png'+revision;
  web.alt=name+' in the web game';
  const options=trial.querySelector('#profiles');
  options.replaceChildren();
  labels.forEach((label,i)=>{
    const b=document.createElement('button');
    b.textContent=letter(key,i)+(label==='Current'?' · Current':'');
    b.title=label;
    b.onclick=()=>choose(i);
    options.append(b);
  });
  controls[1].hidden=key==='fennimore';
  if (key==='fennimore' && expression===2) expressionMode(0);
  choose(selected[key]);
}
controls.forEach((button,index)=>button.onclick=()=>expressionMode(index));
for (const [key,[name,,,,labels]] of Object.entries(cast)) {
  const request=labels.findIndex((_,i)=>letter(key,i)===params.get(key));
  selected[key]=request<0 ? labels.indexOf('Current') : request;
  const b=document.createElement('button');
  b.textContent=name;
  b.value=key;
  b.onclick=()=>selectActor(key);
  trial.querySelector('#actors').append(b);
  const img=images[key]=new Image();
  img.onload=draw;
  img.src=(key==='pruitt'?'pruitt-dock.png':key+'-scene.png')+revision;
}
function fromLink() {
  const key=location.hash.slice(1);
  selectActor(Object.hasOwn(cast,key)?key:'hardtack');
}
window.addEventListener('hashchange',fromLink);
fromLink();
