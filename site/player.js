// Use the official core from npm. No firmware or VICE binaries in the Pages artifact.
async function coreFiles() {
  const response = await fetch('https://registry.npmjs.org/@emulatorjs/core-vice_x64sc/-/core-vice_x64sc-4.2.3.tgz');
  if (!response.ok) throw Error('Could not download VICE');
  const bytes = await response.arrayBuffer();
  const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
  if (Array.from(hash, n => n.toString(16).padStart(2,'0')).join('') !==
      '977c9e538eb9b0e3e293a2aa5f7c2d398c27d1d3222c775a1c83854fed6ce3f7') throw Error('Unexpected VICE archive');
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  const archive = new Uint8Array(await new Response(stream).arrayBuffer());
  const paths = {};
  const field = (start, size) => new TextDecoder().decode(archive.subarray(start,start+size)).split('\0')[0];
  for (let i=0; i<archive.length && archive[i];) {
    const name = field(i,100).split('/').pop();
    const length = parseInt(field(i+124,12),8);
    i += 512;
    if (/^vice_x64sc(?:(?:-legacy)?-wasm\.data|\.json)$/.test(name))
      paths[name] = URL.createObjectURL(new Blob([archive.subarray(i,i+length)]));
    i += Math.ceil(length/512)*512;
  }
  return paths;
}
async function play() {
  const files = await coreFiles();
  let gameStarted;
  const started = new Promise(resolve => { gameStarted = resolve; });
  Object.assign(window, {
    EJS_paths: files, EJS_player:'#game', EJS_core:'c64', EJS_gameUrl:'barnacle.crt',
    EJS_gameName:'Barnacle Bay', EJS_pathtodata:'data/', EJS_startOnLoaded:true,
    EJS_onGameStart:gameStarted, EJS_disableCue:true, EJS_disableAutoLang:false,
    EJS_defaultControls:{0:{0:{value:32,value2:'BUTTON_2'},4:{value:38,value2:'DPAD_UP'},5:{value:40,value2:'DPAD_DOWN'},6:{value:37,value2:'DPAD_LEFT'},7:{value:39,value2:'DPAD_RIGHT'}},1:{},2:{},3:{}}
  });
  const script=document.createElement('script');
  script.src='data/loader.js';
  let timer;
  try {
    const loaded = new Promise((resolve, reject) => {
      script.onload = resolve;
      script.onerror = () => reject(Error('Could not load EmulatorJS. Try again.'));
      document.head.append(script);
    });
    // The loader starts asynchronous work after the script itself loads.
    const timeout = new Promise((_, reject) => {
      timer = setTimeout(() => {
        // A partial initialization can leave global listeners and a running core.
        el('play').textContent = 'Reload player';
        el('play').onclick = () => location.reload();
        reject(Error('Emulator startup timed out.'));
      }, 60000);
    });
    await Promise.race([Promise.all([loaded, started]), timeout]);
    ready();
  } catch (error) {
    script.remove();
    Object.values(files).forEach(url => URL.revokeObjectURL(url));
    throw error;
  } finally {
    clearTimeout(timer);
  }
}

const el = id => document.getElementById(id);
function ready() {
  const game=el('game');
  // Pass the keyboard matrix to VICE alongside the mapped port 2 controls.
  window.EJS_emulator.gameManager.setKeyboardEnabled(true);
  window.addEventListener('keydown', event=>{
    const active=document.pointerLockElement || document.activeElement;
    if (!game.contains(active) || event.ctrlKey || event.metaKey || event.altKey) return;
    if (active.closest('input,textarea,select,button,[contenteditable]')) return;
    if (['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Space'].includes(event.code))
      event.preventDefault();
  },true);
  game.focus({preventScroll:true});
  if (navigator.maxTouchPoints) el('touch').hidden=false;
}
el('play').onclick=async () => {
  el('screen').scrollIntoView({block:'center'});
  el('play').disabled=true;
  el('status').textContent='Loading VICE…';
  try {
    if (!document.createElement('canvas').getContext('webgl')) throw Error('Enable WebGL to play');
    await play();
    el('cover').remove();
    if (!el('touch').hidden) {
      // The cover and running picture have different heights. Recenter
      // after layout and on rotation, unless the reader is in the guide.
      const screen=el('screen');
      let first=true;
      new ResizeObserver(() => {
        const box=screen.getBoundingClientRect();
        const landscape=getComputedStyle(el('console')).display==='grid';
        if ((first ? landscape : box.bottom>0 && box.top<innerHeight) && !document.fullscreenElement)
          screen.scrollIntoView({block:'center'});
        first=false;
      }).observe(screen);
    }
  } catch (error) {
    el('status').textContent=error.message;
    el('play').disabled=false;
  }
};
el('crt').onchange=event=>{
  el('screen').classList.toggle('scan',event.target.checked);
  el('game').focus({preventScroll:true});
};
function input(id,down) {
  window.EJS_emulator.gameManager.simulateInput(0,id,down?1:0);
}
function direction(e) {
  const box=el('pad').getBoundingClientRect();
  const x=e.clientX-box.left-box.width/2, y=e.clientY-box.top-box.height/2;
  [y < -15,y > 15,x < -15,x > 15].forEach((on,i)=>input(4+i,on));
}
for (const id of ['pad','fire']) {
  const button=el(id);
  button.onpointerdown=e=>{
    button.setPointerCapture(e.pointerId);
    if(id==='pad') direction(e); else input(0,true);
  };
  button.onpointermove=e=>{
    if(id==='pad' && button.hasPointerCapture(e.pointerId)) direction(e);
  };
  button.onlostpointercapture=()=>{
    for(const key of id==='pad'?[4,5,6,7]:[0]) input(key,false);
  };
}
