const el = id => document.getElementById(id);
for (const toggle of document.querySelectorAll('[data-layer]')) {
  const update = () => { el('layer-'+toggle.dataset.layer).hidden = !toggle.checked; };
  toggle.addEventListener('change', update);
  update();
}

function setupClaw(figure) {
  const tools=figure.querySelector('.claw-tools');
  const editor=figure.querySelector('.byte-editor');
  const frames=figure.querySelectorAll('.claw-frame, figcaption');
  const [compare,edit]=tools.querySelectorAll('button');
  const zoom=frames[0].querySelector('svg').cloneNode(true);
  zoom.setAttribute('aria-label','Crab with the edited row outlined');
  editor.querySelector('.claw-zoom').append(zoom);
  const outline=zoom.querySelector('rect');
  const cells=editor.querySelector('.byte-cells');
  const palette=['#000000','#b7631e','#ffffff','#af3c58'];
  const names=['Black','Orange','White','Red'];
  let value=0x35;

  const pixels=Array.from({length:4},(_,i)=>{
    const pixel=document.createElementNS(zoom.namespaceURI,'rect');
    pixel.setAttribute('x',8+2*i);
    pixel.setAttribute('y',5);
    pixel.setAttribute('width',2);
    pixel.setAttribute('height',1);
    zoom.insertBefore(pixel,outline);
    const cell=document.createElement('div');
    cell.innerHTML='<button class="ink"></button><button></button><button></button>';
    cells.append(cell);
    const [ink,high,low]=cell.children;
    const shift=6-2*i;
    ink.onclick=()=>{
      const next=((value>>shift)+1)&3;
      render((value & ~(3<<shift)) | (next<<shift));
    };
    high.onclick=()=>render(value^(2<<shift));
    low.onclick=()=>render(value^(1<<shift));
    return {pixel,ink,high,low,shift};
  });

  function render(byte) {
    value=byte;
    const bits=value.toString(2).padStart(8,'0').match(/../g);
    const hex=value.toString(16).toUpperCase().padStart(2,'0');
    editor.querySelector('output').textContent='$'+hex+' = '+bits.join(' ');
    pixels.forEach(({pixel,ink,high,low,shift},i)=>{
      const code=(value>>shift)&3;
      pixel.setAttribute('fill',palette[code]);
      ink.style.background=palette[code];
      ink.style.color=code===2?'black':'white';
      ink.textContent=names[code];
      ink.setAttribute('aria-label',`Pixel ${i+1}, ${names[code]}. Next color`);
      [high,low].forEach((button,j)=>{
        button.textContent=bits[i][j];
        button.setAttribute('aria-label',`Pixel ${i+1}, bit ${j+1}`);
        button.setAttribute('aria-pressed',String(bits[i][j]==='1'));
      });
    });
  }
  for(const button of editor.querySelectorAll('[data-value]'))
    button.onclick=()=>render(Number(button.dataset.value));
  function mode(editing) {
    frames.forEach(frame=>frame.hidden=editing);
    editor.hidden=!editing;
    compare.setAttribute('aria-pressed',String(!editing));
    edit.setAttribute('aria-pressed',String(editing));
  }
  compare.onclick=()=>mode(false);
  edit.onclick=()=>mode(true);
  render(value);
  tools.hidden=false;
}
const claw=el('claw-demo');
if(claw) setupClaw(claw);
