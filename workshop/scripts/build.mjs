// Usage: node build.mjs output-dir [--link https://claude.ai/artifact/...] [--offline] packs-file.js [more-packs.js ...]
// --offline builds the version for an ordinary web host: it saves itself on the phone and needs no Claude.
// Checks every pack, then writes index.html (from the template) and packs.js (all files joined, in order). Exits 1 on any error.
import fs from 'node:fs';import path from 'node:path';import {createHash} from 'node:crypto';import {fileURLToPath} from 'node:url';
let [out,...rest]=process.argv.slice(2),link='';const at=rest.indexOf('--link');if(at>=0)[,link]=rest.splice(at,2);
const off=rest.includes('--offline');rest=rest.filter(x=>x!='--offline');
if(!out||!rest.length){console.error('Usage: node build.mjs output-dir [--link url] packs.js [more.js ...]');process.exit(1)}
const had=new Set;const code=rest.map(f=>fs.readFileSync(f,'utf8').replace(/^QUIZZES\.push\((.*)\);\s*$/gm,(_,x)=>{for(const id of JSON.parse(`[${x}]`))had.add(id);return ''}).trim()).join('\n')+'\n',PACKS=[];new Function('PACK',code)(p=>PACKS.push(p));
const err=[],warn=[],hex=/^#[0-9a-f]{6}$/i,packIds=new Set;
const lum=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255).map(v=>v<=.03928?v/12.92:((v+.055)/1.055)**2.4).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0);
const con=(a,b)=>{const [x,y]=[lum(a),lum(b)].sort((p,q)=>q-p);return (x+.05)/(y+.05)};
if(link&&!/^https:\/\/claude\.ai\/[\w\/-]+$/.test(link))err.push('--link should be the claude.ai artifact link');
for(const P of PACKS){const E=m=>err.push(`${P.id}: ${m}`),W=m=>warn.push(`${P.id}: ${m}`);
 if(!/^[a-z0-9-]+$/.test(P.id||'')||/^(made-|settings$|made$)/.test(P.id))E('id must be lowercase letters, digits and hyphens, and not start with made-');if(packIds.has(P.id))E('this id is used twice');packIds.add(P.id);
 for(const k of ['title','hero'])if(!P[k])E(`${k} is missing`);if(P.title?.length>18)W('long title for the menu');if(/<svg|<script|\son\w+=/i.test(P.hero||''))E('hero must be plain SVG shapes');
 const cols=['bg','btn','pop','popink'].every(k=>hex.test(P[k]||'')||E(`${k} must be a #rrggbb color`));
 if(cols)for(const [a,b,m,n] of [[P.bg,'#fff7f2',5.5,'bg with pale text'],[P.btn,'#fff7f2',4.5,'btn with pale text'],[P.pop,P.popink,4.5,'pop with popink'],[P.pop,P.bg,3,'pop on bg']])if(con(a,b)<m)E(`${n}: contrast ${con(a,b).toFixed(1)}, needs ${m}`);
 if(!(Date.parse(P.added)>0))E('added must be a date such as 2026-12-30T20:00-08:00');if(!P.groups?.length||P.groups.some(g=>!['sports','screen','places','throwback','games','food','now'].includes(g)))E('groups needs one or more of sports, screen, places, throwback, games, food, now');
 const ids=new Set,seen=new Map;let total=0;
 for(const t of P.topics||[]){if(!/^[a-z][a-z0-9]*$/.test(t.id)||t.id=='all'||ids.has(t.id))E(`bad or repeated topic id ${t.id}`);ids.add(t.id);if(!t.name)E(`${t.id} needs a name`);
  if(!hex.test(t.bg)||!hex.test(t.fg))E(`${t.id}: bg and fg must be #rrggbb`);else if(con(t.bg,t.fg)<4.5)E(`${t.id}: contrast ${con(t.bg,t.fg).toFixed(1)}, needs 4.5`);
  if(t.words.length<18)W(`${t.id} has ${t.words.length} words; a fast round can use 18`);
  for(const w of t.words){total++;const n=w.toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();if(!n)E('empty word');if(seen.has(n))E(`"${w}" is in both ${seen.get(n)} and ${t.id}`);seen.set(n,t.id);
   if(!P.long&&/^[A-Z][a-z]+ing (a|an|the|your|on|in|off|like|from|to|for|with|at|over|out|up|while|into) /.test(w))W(`"${w}" reads like a description; use the name of one thing`);
   if(w.length>(P.long?48:34))E(`"${w}" is too long to read across a room`);else if(w.split(/\s+/).some(x=>x.length>14))W(`"${w}" has a very long word`)}}
 if(total<100||total>220)W(`${total} words; the usual size is 120 to 220`);console.log(`${P.title}: ${total} words in ${ids.size} topics`)}
// Bonus questions: this skill's references/quiz folder, or a quiz folder or quiz-<pack id>.js files beside a packs file. JSON files are one <pack id>.json each: {"Word":[[1 easy or 2 hard,"Question","Right answer","Wrong","Wrong"],...]}
const quiz={},own=path.join(path.dirname(fileURLToPath(import.meta.url)),'../references');for(const at of new Set([own,...rest.map(f=>path.dirname(f))])){const dir=path.join(at,'quiz');if(at!=own&&fs.existsSync(at))for(const n of fs.readdirSync(at))if(/^quiz-.+\.js$/.test(n)){const Q={};new Function('QUIZ',fs.readFileSync(path.join(at,n),'utf8'))(Q);Object.assign(quiz,Q)}if(fs.existsSync(dir))for(const n of fs.readdirSync(dir))if(n.endsWith('.json'))quiz[n.slice(0,-5)]=JSON.parse(fs.readFileSync(path.join(dir,n),'utf8'))}
for(const [id,d] of Object.entries(quiz)){const P=PACKS.find(p=>p.id==id),E=m=>err.push(`quiz ${id}: ${m}`);if(!P){delete quiz[id];continue}const W=new Set(P.topics.flatMap(t=>t.words));let n=0;
 for(const [w,qs] of Object.entries(d)){if(!W.has(w))E(`"${w}" is not in the pack`);for(const q of qs){n++;if(![1,2].includes(q[0])||q.length!=5||q.some((x,i)=>i&&(typeof x!='string'||!x)))E(`"${w}" has a broken question`);else if(q[1].length>125||q.slice(2).some(x=>x.length>36)||new Set(q.slice(2).map(x=>x.toLowerCase())).size<3)E(`"${w}": check the lengths and choices of "${q[1]}"`)}}
 console.log(`${P.title}: ${n} bonus questions about ${Object.keys(d).length} words`)}
for(const id of had)if(!quiz[id]){if(off)err.push(`the game has bonus questions for ${id}: save its quiz-${id}.js beside the packs file`);else warn.push(`kept the live bonus questions for ${id}; its quiz-${id}.js must stay in the artifact`)}
const qids=[...new Set([...Object.keys(quiz),...had])];
warn.forEach(w=>console.log('Warning: '+w));err.forEach(e=>console.error('Error: '+e));if(err.length)process.exit(1);
const A=path.join(path.dirname(fileURLToPath(import.meta.url)),'../assets'),put=(f,d)=>fs.writeFileSync(path.join(out,f),d);
const head=off?`<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-180.png"><meta name="theme-color" content="#241a22"><meta name="robots" content="noindex">
<style>@font-face{font-family:Gabarito;src:url(gabarito.woff2) format("woff2");font-weight:400 900}</style>`:'<link href="https://fonts.googleapis.com/css2?family=Gabarito:wght@500;700;800&display=swap" rel="stylesheet">';
const html=fs.readFileSync(path.join(A,'template.html'),'utf8').replace('{{HEAD}}',()=>head).replace('{{LINK}}',link).replace('{{OFFLINE}}',String(off));
fs.mkdirSync(out,{recursive:true});put('index.html',html);put('sounds.js',`window.SOUNDS={dramaHit:2.7,${['drama','trombone'].map(k=>`${k}:"${fs.readFileSync(path.join(A,k+'.mp3')).toString('base64')}"`).join()}};\n`);for(const f of fs.readdirSync(out))if(/^quiz-.+\.js$/.test(f))fs.unlinkSync(path.join(out,f));
for(const [id,d] of Object.entries(quiz))put(`quiz-${id}.js`,`QUIZ[${JSON.stringify(id)}]=${JSON.stringify(d)};\n`);put('packs.js',code+(qids.length?`QUIZZES.push(${qids.map(x=>JSON.stringify(x)).join()});\n`:''));
if(off){const extra=['gabarito.woff2','font-license.txt','icon-180.png','icon-192.png','icon-512.png'];for(const f of extra)fs.copyFileSync(path.join(A,'offline',f),path.join(out,f));
 const man=JSON.stringify({name:'Tilt Trivia',short_name:'Tilt Trivia',id:'./',start_url:'./',scope:'./',display:'standalone',background_color:'#241a22',theme_color:'#241a22',icons:[192,512].map(n=>({src:`icon-${n}.png`,sizes:`${n}x${n}`,type:'image/png'}))},null,1);put('manifest.webmanifest',man);
 const files={};for(const f of ['index.html','packs.js','sounds.js','manifest.webmanifest',...extra,...Object.keys(quiz).map(k=>`quiz-${k}.js`)])if(f!='font-license.txt')files[f=='index.html'?'./':f]=createHash('sha256').update(fs.readFileSync(path.join(out,f))).digest('hex').slice(0,16);
 put('sw.js',fs.readFileSync(path.join(A,'offline/sw.js'),'utf8').replace('{{FILES}}',JSON.stringify(files)))}
console.log('Built '+path.resolve(out)+(off?' for offline play':''));
