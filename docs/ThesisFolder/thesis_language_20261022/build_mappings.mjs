import fs from 'node:fs/promises';
import path from 'node:path';
const root='C:/Repos/MscThesis', work=root+'/generated_files/thesis_language_20261022', base=root+'/docs/thesis_sections';
const old=JSON.parse(await fs.readFile(root+'/generated_files/thesis_review_20261021/content.json','utf8'));
const clean=s=>s.replace(/\[([^\]]+)\]\([^)]+\)/g,'$1').replace(/`([^`]+)`/g,'$1').replace(/\*\*([^*]+)\*\*/g,'$1');
function parse(s){
 const lines=s.replace(/\r/g,'').split('\n'),out=[];let buf=[];
 const flush=()=>{if(buf.length){out.push({kind:'p',text:clean(buf.join(' '))});buf=[];}};
 for(let i=0;i<lines.length;i++){
  const l=lines[i];if(/^## (Kapcsolódó belső források|Szerkesztési jegyzetek|Véglegesítési ellenőrzőlista)/.test(l))break;
  if(l.startsWith('> '))continue;if(!l.trim()){flush();continue;}
  if(l.startsWith('![')){flush();out.push({kind:'image'});continue;}
  if(l.startsWith('```')){flush();const code=[];while(++i<lines.length&&!lines[i].startsWith('```'))code.push(lines[i]);out.push({kind:'code',text:code.join('\n')});continue;}
  if(l.startsWith('|')){flush();const rows=[];while(i<lines.length&&lines[i].startsWith('|')){const cells=lines[i].split('|').slice(1,-1).map(v=>clean(v.trim()));if(!cells.every(v=>/^:?-+:?$/.test(v)))rows.push(cells);i++;}i--;out.push({kind:'table',rows});continue;}
  const h=l.match(/^(#{1,4})\s+(.+)$/);if(h){flush();out.push({kind:'h',level:h[1].length,text:h[2]});continue;}
  if(l.startsWith('- ')){flush();out.push({kind:'bullet',text:clean(l.slice(2))});continue;}
  buf.push(l);
 }flush();return out;
}
const names=(await fs.readdir(base)).filter(n=>/^\d\d_.*\.md$/.test(n)).sort();
const sections=[];for(const name of names)sections.push({name,blocks:parse(await fs.readFile(path.join(base,name),'utf8'))});
const a=sections[0].blocks,hu=a.findIndex(b=>b.text==='Magyar absztrakt'),en=a.findIndex(b=>b.text==='Angol absztrakt');
const current={hu:a.slice(hu+1,en),en:a.slice(en+1),chapters:sections.slice(1,10)};
current.chapters[8].blocks[0].text='Irodalomjegyzék';
current.chapters.push(old.chapters[9]);
const changes=[];
function pair(ob,nb,label){
 if(ob.length!==nb.length)throw Error(label+' block count '+ob.length+' -> '+nb.length);
 for(let i=0;i<ob.length;i++){
  const p=ob[i],q=nb[i];if(p.kind!==q.kind)throw Error(label+' kind mismatch '+i);
  if(p.kind==='image')continue;
  if(p.kind==='table'){if(p.rows.length!==q.rows.length)throw Error('table shape');for(let r=0;r<p.rows.length;r++)for(let c=0;c<p.rows[r].length;c++)add(p.rows[r][c],q.rows[r][c],label);}
  else add((p.kind==='bullet'?'• ':'')+p.text,(q.kind==='bullet'?'• ':'')+q.text,label);
 }
}
function add(before,after,section){if(before!==after)changes.push({before,after,section});}
pair(old.hu,current.hu,'hu');pair(old.en,current.en,'en');
for(let i=0;i<old.chapters.length;i++)pair(old.chapters[i].blocks,current.chapters[i].blocks,old.chapters[i].name);
await fs.writeFile(work+'/mappings.json',JSON.stringify(changes,null,2),'utf8');
await fs.writeFile(work+'/content.json',JSON.stringify(current,null,2),'utf8');
console.log('Prepared '+changes.length+' text updates; English abstract and bibliography preserved.');
