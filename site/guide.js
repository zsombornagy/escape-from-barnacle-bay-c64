const el = id => document.getElementById(id);
for (const toggle of document.querySelectorAll('[data-layer]')) {
  const update = () => { el('layer-'+toggle.dataset.layer).hidden = !toggle.checked; };
  toggle.addEventListener('change', update);
  update();
}
