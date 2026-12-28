const el = id => document.getElementById(id);
for (const toggle of document.querySelectorAll('[data-layer]')) {
  const update = () => { el('layer-'+toggle.dataset.layer).hidden = !toggle.checked; };
  toggle.addEventListener('change', update);
  update();
}

const claw=document.querySelector('.claw');
if (claw) {
  const toggle=claw.querySelector('button');
  toggle.onclick=()=>{
    const moved=toggle.getAttribute('aria-pressed')!=='true';
    toggle.setAttribute('aria-pressed',String(moved));
    claw.querySelectorAll('.claw-frame').forEach((frame,i)=>frame.hidden=i!==Number(moved));
  };
}
