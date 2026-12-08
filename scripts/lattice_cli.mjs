import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {createRequire} from 'node:module';
import {openCore,buildLattice,edgesFor,decode,lexicalCost} from '../core/lattice.mjs';
const require=createRequire(import.meta.url);
const [converterFile,statsFile,manifest,mode,input]=process.argv.slice(2);
if(!converterFile||!statsFile||!manifest||!mode||!input)throw Error('usage: lattice_cli.mjs converter stats manifest cvss|plain text OR eval path');
const {core,converter}=openCore(converterFile);
process.env.CVNSS_CONVERTER=path.resolve(converterFile);
const {encode,decode:codecDecode}=require('../vendor/Student/prepare.cjs');
const stats=JSON.parse(fs.readFileSync(statsFile,'utf8'));
function checkedIds(s){const t=encode(s).ids;if(codecDecode(t)!==s)throw Error('edge codec roundtrip');return t}
function run(items,task){
  const lattices=items.map(r=>buildLattice(r.input,{core,converter,mode:task,lexicon:stats.lexicon}));
  const edges=lattices.map(l=>edgesFor(l));
  const records=edges.flatMap(es=>es.map(e=>{
    const prefix=checkedIds(e.p+e.gap).slice(0,-1),suffix=checkedIds(e.w).slice(1,-1);
    if(!suffix.length||prefix.length+suffix.length>257)throw Error('edge context budget');
    return {ids:[...prefix,...suffix],offset:prefix.length};
  }));
  if(records.length>20000)throw Error('batch edge budget');
  let neural=[];
  if(records.length){
    const child=spawnSync(process.env.PYTHON||'python',[fileURLToPath(new URL('./neural_edges.py',import.meta.url)),'--manifest',manifest],{input:JSON.stringify(records),encoding:'utf8',maxBuffer:16*1024*1024,timeout:180000});
    if(child.status!==0)throw Error(child.error?.message||child.stderr||'neural scorer failed');
    neural=JSON.parse(child.stdout);
  }
  let offset=0;
  return lattices.map((l,i)=>{
    const es=edges[i],n=neural.slice(offset,offset+es.length);offset+=es.length;
    const lex=lexicalCost(es,stats),combined=lex.map((v,j)=>0.35*v+n[j]);
    const v=decode(l,combined),d=decode(l,combined,'dijkstra'),a=decode(l,combined,'astar');
    if(Math.abs(v.cost-d.cost)>1e-8||Math.abs(v.cost-a.cost)>1e-8)throw Error('search disagreement');
    return {input:items[i].input,target:items[i].target,canonical:l.slots.map(s=>s.gap+s.choices[0]).join('')+l.tail,lexical:decode(l,lex).text,neural:decode(l,n).text,hybrid:v.text,cost:v.cost,expanded:{viterbi:v.expanded,dijkstra:d.expanded,astar:a.expanded},optimality:v.optimality,slots:l.slots.length,candidates:l.slots.map(s=>s.choices.length)};
  });
}
if(mode==='eval'){
  const data=JSON.parse(fs.readFileSync(input,'utf8'));
  const output={coverage:data.coverage};
  for(const split of ['dev','test']){
    const rows=data[split].slice(0,24),r=run(rows,'cvss');
    output[split]={n:r.length,exact:Object.fromEntries(['canonical','lexical','neural','hybrid'].map(k=>[k,r.length?r.filter(x=>x[k]===x.target).length/r.length:null])),search_expanded:Object.fromEntries(['viterbi','dijkstra','astar'].map(k=>[k,r.reduce((s,x)=>s+x.expanded[k],0)]))};
  }
  console.log(JSON.stringify(output,null,2));
}else console.log(JSON.stringify(run([{input}],mode)[0],null,2));
