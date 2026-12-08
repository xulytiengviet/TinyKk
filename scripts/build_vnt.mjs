// Bounded corpus pilot; retains original source groups and split. No corpus redistribution.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {createRequire} from 'node:module';
import {openCore,fold,buildLattice,edgesFor} from '../core/lattice.mjs';
const require=createRequire(import.meta.url);
const [src,out,converterFile]=process.argv.slice(2);
if(!src||!out||!converterFile)throw Error('usage: build_vnt.mjs sample.jsonl output-dir converter.cjs');
const {core,converter}=openCore(converterFile);
process.env.CVNSS_CONVERTER=path.resolve(converterFile);
const {encode,decode}=require('../vendor/Student/prepare.cjs');
const uni=Object.create(null),bi=Object.create(null),outgoing=Object.create(null),lexicon=Object.create(null);
const rows=fs.readFileSync(src,'utf8').trim().split(/\r?\n/).map(JSON.parse);
if(rows.length>20000)throw Error('bounded pilot: at most 20000 source rows');
const splits={train:[],dev:[],test:[]},examples={train:[],dev:[],test:[]},seen=new Set(),groups=new Map(),challengeSeen=new Set(),latticeTrain=[];
const coverage=Object.fromEntries(['train','dev','test'].map(s=>[s,{attempted:0,covered:0,ambiguous:0,duplicates:0}]));
const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const inc=(o,k)=>o[k]=(o[k]||0)+1;
function ids(text){const x=encode(text).ids;if(decode(x)!==text)throw Error('codec roundtrip');return x}
function add(split,r){
  const key=(r.kind==='cpt'?r.text:r.prompt).normalize('NFC').toLowerCase().replace(/\s+/g,' ').trim();
  if(seen.has(key))return false;
  let t,mask,prefix=null;
  if(r.kind==='cpt'){t=ids(r.text);mask=t.map((_,i)=>i>0)}
  else{prefix=ids('Hỏi: '+r.prompt+'\nĐáp: ').slice(0,-1);const suffix=ids(r.answer).slice(1);t=[...prefix,...suffix];mask=t.map((_,i)=>i>=prefix.length);if(r.kind==='choice'&&suffix[0]!==r.answer.charCodeAt(0)+27)throw Error('choice ABI')}
  if(t.length>257)return false;
  seen.add(key);splits[split].push({...r,ids:t,mask,prefix,bytes:Buffer.byteLength(r.kind==='cpt'?r.text:r.prompt)});return true;
}
function chunks(text){
  const a=[];let s='';
  for(const w of text.trim().split(/\s+/u)){if(Buffer.byteLength(w)>110)continue;const next=s?s+' '+w:w;if(Buffer.byteLength(next)>110){if(s)a.push(s);s=w}else s=next}
  if(s)a.push(s);return a;
}
for(const r of rows){
  const split={train:'train',validation:'dev',test:'test'}[r.split];
  if(!split||typeof r.text!=='string'||sha(r.text)!==r.id||!r.doc_id||!r.source||!r.url||!r.license||r.attribution==null)throw Error('invalid source row');
  const group=r.source+':'+r.doc_id;if(groups.has(group)&&groups.get(group)!==split)throw Error('cross-split group');groups.set(group,split);
  const meta={split,lang:'vi',group,source:r.source,source_id:r.id,url:r.url,license:r.license,attribution:r.attribution};
  for(const text of chunks(r.text)){
    if(!add(split,{...meta,kind:'cpt',text}))continue;
    const spans=core.analyze(text).spans;
    if(split==='train'){
      let prev='';
      for(const s of spans){
        if(s.kind==='separator')continue;
        const w=s.raw;
        inc(uni,w);inc(bi,JSON.stringify([prev,w]));inc(outgoing,prev);prev=w;
        if(s.kind==='syllable'&&w===w.toLowerCase()&&/^\p{L}+$/u.test(w)){
          const k=fold(w);if(/^[a-z]+$/.test(k)){lexicon[k]??=[];if(!lexicon[k].includes(w))lexicon[k].push(w)}
        }
      }
    }
    // Build a reversible CVSS challenge for one short contiguous phrase;
    // skip spans that cannot be represented without losing the original.
    const words=text.split(' ');
    if(words.length<2)continue;
    const phrase=words.slice(0,Math.min(words.length,5)).join(' ');
    const code=core.analyze(phrase).cvss;
    const lattice=buildLattice(code,{core,converter});
    coverage[split].attempted++;
    const original=core.analyze(phrase).spans.filter(s=>s.kind!=='separator').map(s=>s.raw);
    if(original.length!==lattice.slots.length||original.some((w,i)=>!lattice.slots[i].choices.includes(w)))continue;
    if(lattice.slots.map((s,i)=>s.gap+original[i]).join('')+lattice.tail!==phrase)continue;
    coverage[split].covered++;
    if(!lattice.slots.some(s=>s.choices.length>1))continue;
    coverage[split].ambiguous++;
    if(lattice.slots.map((s,i)=>s.gap+original[i]).join('')+lattice.tail!==phrase)continue;
    if(examples[split].length>=128)continue;
    const challengeKey=code.normalize('NFC').toLowerCase();
    if(challengeSeen.has(challengeKey)){coverage[split].duplicates++;continue;}challengeSeen.add(challengeKey);
    examples[split].push({input:code,target:phrase,group,source_id:r.id,source:r.source,url:r.url,license:r.license,attribution:r.attribution});
    add(split,{...meta,kind:'sft',prompt:'Khôi phục: '+code,answer:phrase});
    if(split==='train'){
      const edges=edgesFor(lattice).map(e=>{const prefix=ids(e.p+e.gap).slice(0,-1),suffix=ids(e.w).slice(1,-1);return {...e,ids:[...prefix,...suffix],offset:prefix.length}});
      if(edges.length<=128&&edges.every(e=>e.ids.length<=257&&e.offset<e.ids.length))latticeTrain.push({gold:original,edges});
    }
    const idx=lattice.slots.findIndex(s=>s.choices.length>1),correct=original[idx];
    const wrong=lattice.slots[idx].choices.filter(w=>w!==correct).slice(0,2);
    if(wrong.length===2){const options=[...wrong];const position=parseInt(sha(code).slice(0,4),16)%3;options.splice(position,0,correct);
      add(split,{...meta,kind:'choice',prompt:code+' | '+options.map((w,i)=>'ABC'[i]+': '+w).join(' '),answer:'ABC'[position]});}
  }
}
// Existing synthetic fixtures provide English replay and bounded long/choice coverage.
// Distinguish source clearly; this is NOT a multilingual capability retention benchmark.
for(const line of fs.readFileSync(new URL('../data/smoke.jsonl',import.meta.url),'utf8').trim().split(/\r?\n/)){
  const r=JSON.parse(line);add(r.split,r);
}
for(const [k,v] of Object.entries(lexicon))lexicon[k]=v.sort((a,b)=>(uni[b]||0)-(uni[a]||0)||a.localeCompare(b,'vi')).slice(0,31);
fs.mkdirSync(out,{recursive:false});
const dataset={mode:'cvnss',converter_sha256:sha(fs.readFileSync(converterFile)),input_sha256:sha(fs.readFileSync(src)),data:splits};
fs.writeFileSync(path.join(out,'dataset.json'),JSON.stringify(dataset));
fs.writeFileSync(path.join(out,'lexicon.json'),JSON.stringify({lexicon,unigram:uni,bigram:bi,outgoing}));
fs.writeFileSync(path.join(out,'lattice-eval.json'),JSON.stringify({dev:examples.dev,test:examples.test,coverage}));
fs.writeFileSync(path.join(out,'lattice-train.json'),JSON.stringify(latticeTrain));
console.log(JSON.stringify({lattice_train:latticeTrain.length,coverage,source_rows:rows.length,train_lexicon:Object.keys(lexicon).length,rows:Object.fromEntries(Object.entries(splits).map(([s,v])=>[s,v.length])),lattice_examples:Object.fromEntries(Object.entries(examples).map(([s,v])=>[s,v.length]))}));
