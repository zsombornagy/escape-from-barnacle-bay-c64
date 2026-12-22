// Decode the same four cells across three rows of cells as the VIC-II.
// Use the generated XOR instructions so this stays in sync with animate.py.
import fs from 'node:fs';

export function clawDemo() {
  const cart = fs.readFileSync('barnacle.crt');
  const start = 64 + 4*8208 + 16;
  const room = cart.subarray(start, start+6000);
  const poses = fs.readFileSync('data/poses.h','utf8');
  const body = poses.match(/void crabLeft\(void\)\{([^}]+)\}/)[1];
  const colors = '000000 ffffff af3c58 7ef3d6 aa40f5 62d532 2c3dec ffff46 b7631e 775300 ee7b95 626262 949494 b7ff86 7385ff cdcdcd'.split(' ');
  function frame() {
    const paths = colors.map(()=>'');
    for(let y=0;y<24;y++) for(let x=0;x<16;x++){
      const cell=416+40*(y>>3)+(x>>2);
      const screen=room[4800+cell];
      const code=room[cell*8+(y%8)]>>(6-2*(x%4)) & 3;
      const ink=[0,screen>>4,screen&15,room[5400+cell]][code];
      paths[ink]+=`M${2*x} ${y}h2v1h-2Z`;
    }
    const byte=room[0xd0d];
    const bits=byte.toString(2).padStart(8,'0').match(/../g).join(' ');
    return `<div class="claw-frame">
      <svg viewBox="0 0 32 24" role="img" aria-label="Beach crab with four pixels of its left claw outlined">
        ${paths.map((d,i)=>d?`<path fill="#${colors[i]}" d="${d}"/>`:'').join('')}
        <rect x="8" y="5" width="8" height="1" stroke="#8ce5cd" stroke-width=".22" fill="none"/>
      </svg>
      <code>$ED0D &nbsp; $${byte.toString(16).toUpperCase()} &nbsp; ${bits}</code>
    </div>`;
  }
  const rest=frame();
  for(const [,addr,mask] of body.matchAll(/REG\((0x\w+)\) \^= (0x\w+);/g)){
    room[Number(addr)-0xe000]^=Number(mask);
  }
  const snap=frame();
  if(!rest.includes('00 11 01 01') || !snap.includes('11 11 01 01') ||
     room[4800+417]!==0x81 || room[5400+417]!==2) throw Error('Update the claw example');
  return `<figure class="claw" id="claw-demo">
    <div aria-live="polite">${rest}${snap.replace('class="claw-frame"','class="claw-frame" hidden')}</div>
    <figcaption><button type="button" aria-pressed="false">Move the claw</button>
    <p>The outline marks four pixels. The number under the picture is the byte at memory address <code>$ED0D</code>. Each press of the button flips the first two bits between <code>00</code> and <code>11</code>.</p></figcaption>
  </figure>`;
}
