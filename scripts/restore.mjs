// SDK: score the finite candidate lattice, then call upstream KiFa exact search.
import fs from 'node:fs';import path from 'node:path';import {spawnSync} from 'node:child_process';import {createRequire} from 'node:module';
import {openCore,graph,edgesFor,decode} from '../core/universal.mjs';
const [converterPath,lexFile,checkpoint,ranker,mode,input]=process.argv.slice(2);
if(!input||!['cvss','plain','cqn'].includes(mode))throw Error('usage: restore converter lexicon checkpoint ranker mode text');
const {core,converter}=openCore(converterPath);process.env.CVNSS_CONVERTER=path.resolve(converterPath);delete process.env.PROTECTED_TERMS;
const {encode,decode:codecDecode}=createRequire(import.meta.url)('../vendor/Student/prepare.cjs');
const enc=s=>{const t=encode(s).ids;if(codecDecode(t)!==s)throw Error('codec');return t};
const l=graph(input,{core,converter,mode,lexicon:JSON.parse(fs.readFileSync(lexFile,'utf8'))});
const edges=edgesFor(l,{maxEdges:2000});
const es=edges.map(e=>{const p=enc(e.p+e.gap).slice(0,-1),w=enc(e.w).slice(1,-1);return {...e,ids:[...p,...w],offset:p.length}});
const child=spawnSync(process.env.PYTHON||'python',['-m','tinykk.lattice_score','--checkpoint',checkpoint,'--ranker',ranker],{input:JSON.stringify(es),encoding:'utf8',maxBuffer:4*1024*1024,timeout:180000});
if(child.status!==0)throw Error(child.error?.message||child.stderr||'scorer error');
const scores=JSON.parse(child.stdout);if(scores.length!==edges.length||scores.some(x=>!Number.isFinite(x)))throw Error('invalid score');
const maxima=l.slots.map(()=>-Infinity);edges.forEach((e,i)=>maxima[e.t]=Math.max(maxima[e.t],scores[i]));
const costs=edges.map((e,i)=>maxima[e.t]-scores[i]);
const result=decode(l,costs,'viterbi'),alt=decode(l,costs,'astar');
if(Math.abs(result.cost-alt.cost)>1e-8)throw Error('search disagreement');
console.log(JSON.stringify({text:result.text,cost:result.cost,slots:l.slots.length,optimality:'exact first-order additive energy',mode}));
