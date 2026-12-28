// Compile the numbered Markdown chapters at deployment time. No client-side parser.
import {clawDemo} from "./claw.mjs";
import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
const {marked} = await import(pathToFileURL(process.argv[2]));
const guide = 'docs/guide/';
const build = (process.env.GITHUB_SHA || execFileSync('git',['rev-parse','HEAD'],{encoding:'utf8'})).slice(0,7);
const read = file => fs.readFileSync(file,'utf8');
const parts = fs.readdirSync(guide).filter(f=>/^\d\d-.*\.md$/.test(f)).sort();
const [intro,controls,overview] = read(guide+parts.shift()).split(/^## (?:How to play|Behind the port)$/m);
const links = [];
const layers = {room:'Scenery',body:'Body',detail:'White detail',pointer:'Cursor',panel:'Text panel'};

function image(file) {
  if (!/^images\/[\w-]+\.(png|gif)$/.test(file) && file!=='../walk.gif') throw Error(file);
  const bytes=fs.readFileSync(guide+file);
  const name=file.split('/').pop();
  fs.writeFileSync('_site/images/'+name,bytes);
  return 'images/'+name+'?v='+createHash('sha256').update(bytes).digest('hex').slice(0,12);
}
function inspector() {
  const keys=Object.keys(layers);
  return `<figure class="inspector"><div class="stack" role="img" aria-label="Layers of the first playable frame">
    ${keys.map(k=>`<img id="layer-${k}" src="${image('images/'+k+'.png')}" alt="" loading="lazy">`).join('')}
    </div><fieldset><legend>Toggle the layers</legend>
    ${keys.map(k=>`<label><input type="checkbox" checked data-layer="${k}"> ${layers[k]}</label>`).join('')}
    </fieldset></figure>`;
}
fs.mkdirSync('_site/images',{recursive:true});
const chapters=parts.map(file=>{
  const id='guide-'+file.slice(3,-3);
  const md=read(guide+file);
  const heading=md.match(/^## (.+)$/m)[1];
  links.push(`<a href="#${id}">${heading}</a>`);
  const body=marked.parse(md)
    .replace("<!-- claw-demo -->",clawDemo)
    .replace(/<img src="([^"]+)" alt="([^"]*)">/g,(_,src,alt)=>{
      const url=image(src);
      if(src==='images/screen.png') return inspector();
      return `<a class="plate" target="_blank" rel="noopener" href="${url}"><img loading="lazy" src="${url}" alt="${alt}"></a>`;
    })
    .replaceAll('<p><figure','<figure').replaceAll('</figure></p>','</figure>')
    .replaceAll('<table>','<div class="scroll"><table>').replaceAll('</table>','</table></div>');
  return `<article id="${id}">${body}<a class="back" href="#screen">↑ Back to the game</a> · <a class="back" href="#guide">Chapters</a></article>`;
});
// Open diagrams and related pages separately so the running cartridge survives.
const page=read('site/index.html')
  .replace('{{intro}}',marked.parse(intro))
  .replace('{{controls}}',marked.parse(controls))
  .replace('{{overview}}',marked.parse(overview))
  .replace('{{links}}',links.join('\n'))
  .replace('{{chapters}}',()=>chapters.join('\n'))
  .replaceAll('{{build}}',build)
  .replace(/<a href="(https?:[^"]+|animations\.html|LICENSE|data\/LICENSE)"/g,
    '<a target="_blank" rel="noopener" href="$1"')
  .replace('href="style.css"',`href="style.css?v=${build}"`)
  .replace('src="twilight.png"',`src="twilight.png?v=${build}"`)
  .replace('src="player.js"',`src="player.js?v=${build}"`);
if (page.includes('{{') || !page.includes('layer-room')) throw Error('Incomplete page');
fs.writeFileSync('_site/index.html',page);
