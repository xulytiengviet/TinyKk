// Derive silver (source-supervised) lattice tasks. Held-out input duplicates rejected.
import fs from 'node:fs';import path from 'node:path';
import {createRequire} from 'node:module';
import {openCore,graph,covers,edgesFor} from '../core/universal.mjs';
const [sample,lexFile,out,converterPath]=process.argv.slice(2);
if(!sample||!lexFile||!out||!converterPath)throw Error('usage: silver.mjs sample lexicon out converter');
const {core,converter}=openCore(converterPath),lexicon=JSON.parse(fs.readFileSync(lexFile,'utf8'));
process.env.CVNSS_CONVERTER=path.resolve(converterPath);delete process.env.PROTECTED_TERMS;
const {encode,decode}=createRequire(import.meta.url)('../vendor/Student/prepare.cjs');
const ids=s=>{const x=encode(s).ids;if(decode(x)!==s)throw Error('codec');return x};
const strip=s=>s.normalize('NFD').replace(/\p{M}/gu,'').replace(/đ/g,'d').replace(/Đ/g,'D').normalize('NFC');
const data={train:[],validation:[],test:[]},seen=new Set(),stats={};
for(const split of Object.keys(data))stats[split]={attempted:0,covered:0,uncovered:0,duplicate:0,refused:0};
const rows=fs.readFileSync(sample,'utf8').trim().split(/\r?\n/).map(JSON.parse);
for(const r of rows){
 const split=r.split,s=stats[split];if(!s)throw Error('split');
 const spans=core.analyze(r.text).spans.filter(z=>z.kind!=='separator').slice(0,5);if(spans.length<2)continue;
 const target=r.text.slice(0,spans.at(-1).end);
 for(const mode of ['cvss','plain']){
  const input=mode==='cvss'?core.analyze(target).cvss:strip(target);
  if(input===target)continue;
  const key=mode+'\0'+input.normalize('NFC').toLowerCase();
  if(seen.has(key)){s.duplicate++;continue}seen.add(key);s.attempted++;
  try{
   const l=graph(input,{core,converter,mode,lexicon});
   if(!covers(l,target,core)){s.uncovered++;continue}
   const gold=core.analyze(target).spans.filter(z=>z.kind!=='separator').map(z=>z.raw);
   const es=edgesFor(l);
   if(es.length>128){s.refused++;continue}
   const edges=es.map(e=>{const p=ids(e.p+e.gap).slice(0,-1),w=ids(e.w).slice(1,-1);return {t:e.t,p:e.p,w:e.w,ids:[...p,...w],offset:p.length}});
   if(edges.some(e=>e.ids.length>65||e.offset>=e.ids.length)){s.refused++;continue}
   s.covered++;data[split].push({mode,gold,edges});
  }catch(e){if(!/budget/.test(e.message))throw e;s.refused++}
 }
}
fs.writeFileSync(out,JSON.stringify({schema:1,data,stats}));console.log(JSON.stringify(stats));
