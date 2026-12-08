// TinyKk v0.2: exact first-order lattice, using the upstream KiFa search.
import {search} from '../vendor/kifa/src/search.js';
import {createCore,ORACLE_SHA256} from '../vendor/TriNet/trinet/core.mjs';
import {createRequire} from 'node:module';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {resolve} from 'node:path';
const require=createRequire(import.meta.url);
export const fold=s=>s.normalize('NFD').replace(/\p{M}/gu,'').replace(/đ/g,'d').replace(/Đ/g,'D').normalize('NFC').toLowerCase();
export function openCore(file){
  const p=resolve(file),hash=createHash('sha256').update(readFileSync(p)).digest('hex');
  if(hash!==ORACLE_SHA256)throw Error('converter hash mismatch');
  const converter=require(p);
  return {converter,core:createCore(converter)};
}
const word=/^\p{L}[\p{L}\p{M}]*$/u;
const safeWord=s=>typeof s==='string'&&word.test(s)&&s.length<=64;
export function buildLattice(text,{core,converter,mode='cvss',lexicon={},protectedTerms=[],maxSlots=128,maxCandidates=32}){
  if(typeof text!=='string'||!text.isWellFormed()||text.length>8192)throw Error('invalid input');
  if(!['cvss','plain'].includes(mode)||!Number.isInteger(maxSlots)||maxSlots<1||maxSlots>128||!Number.isInteger(maxCandidates)||maxCandidates<1||maxCandidates>64)throw Error('invalid lattice config');
  const protectedSet=new Set(protectedTerms);
  const spans=core.analyze(text,{source:mode==='cvss'?'cvss':'cqn'}).spans;
  const slots=[];let gap='';
  for(const span of spans){
    if(span.kind==='separator'){gap+=span.raw;continue}
    const raw=span.raw;let choices=[raw],kind='literal';
    if(!protectedSet.has(raw)&&safeWord(raw)&&!(/^[A-Z]{2,}$/.test(raw))&&raw===raw.toLowerCase()){
      if(mode==='cvss'&&span.kind==='syllable'){
        const info=converter.inspectWord(raw,'cvss');
        const valid=[info.selected,...info.candidates].filter(w=>safeWord(w)&&converter.fromCqn(w).cvss===raw);
        if(valid.length){choices=valid;kind='cvss'}
      }else if(mode==='plain'&&/^[a-z]+$/.test(raw)){
        const values=Object.hasOwn(lexicon,raw)?lexicon[raw]:[];
        if(!Array.isArray(values))throw Error('invalid lexicon');
        choices=[raw,...values.filter(w=>safeWord(w)&&fold(w)===raw)];kind='plain';
      }
    }
    choices=[...new Set(choices)];
    if(choices.length>maxCandidates)throw Error('candidate budget exceeded; refuse instead of silently pruning');
    if(slots.length>=maxSlots)throw Error('slot budget exceeded');
    slots.push({raw,gap,choices,kind});gap='';
  }
  return {slots,tail:gap,mode};
}
export function edgesFor(lattice,{maxEdges=20000}={}){
  const result=[];
  for(let t=0;t<lattice.slots.length;t++){
    const s=lattice.slots[t],prev=t?lattice.slots[t-1].choices:[''];
    for(const p of prev)for(const w of s.choices){
      if(result.length>=maxEdges)throw Error('edge budget exceeded');
      result.push({t,p,w,gap:s.gap});
    }
  }return result;
}
export function decode(lattice,costs,method='viterbi'){
  const edges=edgesFor(lattice);
  if(!Array.isArray(costs)||costs.length!==edges.length||costs.some(x=>!Number.isFinite(x)||x<0))throw Error('invalid edge costs');
  const layers=lattice.slots.map(()=>new Map()),minimum=lattice.slots.map(()=>Infinity);
  for(let i=0;i<edges.length;i++){const e=edges[i],cost=costs[i],layer=layers[e.t];if(!layer.has(e.p))layer.set(e.p,[]);layer.get(e.p).push({state:e.w,label:e.w,cost});minimum[e.t]=Math.min(minimum[e.t],cost)}
  const suffix=[...minimum,0];for(let i=minimum.length-1;i>=0;i--)suffix[i]+=suffix[i+1];
  const graph={start:'',length:layers.length,edges:(t,p)=>layers[t].get(p)||[],suffixLowerBounds:()=>suffix};
  const r=search(graph,method);
  const text=r.path.map((w,i)=>lattice.slots[i].gap+w).join('')+lattice.tail;
  return {...r,text,algorithm:method,optimality:'exact for supplied first-order finite lattice; not full-context Transformer MAP'};
}
export function lexicalCost(edges,stats){
  const uni=stats.unigram||{},bi=stats.bigram||{},tot=stats.outgoing||{};
  const vocab=Math.max(1,Object.keys(uni).length+1);
  return edges.map(({p,w})=>{
    const key=JSON.stringify([p,w]);
    const c=Object.hasOwn(bi,key)?bi[key]:0,n=Object.hasOwn(tot,p)?tot[p]:0;
    return -Math.log((c+1)/(n+vocab));
  });
}
