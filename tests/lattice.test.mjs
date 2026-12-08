import test from 'node:test';
import assert from 'node:assert/strict';
import {openCore,buildLattice,edgesFor,decode,lexicalCost} from '../core/lattice.mjs';
const {core,converter}=openCore(process.env.CVNSS_CONVERTER||'vendor/B27/cvnss.cjs');
test('ambiguous code candidates and untouched literals',()=>{
 const l=buildLattice('lij, hoal https://example.org/a AI',{core,converter});
 assert(l.slots[0].choices.includes('lí')&&l.slots[0].choices.includes('lý'));
 assert(l.slots[1].choices.includes('hòa')&&l.slots[1].choices.includes('hoà'));
 const es=edgesFor(l),cost=es.map(e=>e.w==='lý'||e.w==='hoà'?0:1);
 for(const method of ['viterbi','dijkstra','astar'])assert.equal(decode(l,cost,method).text,'lý, hoà https://example.org/a AI');
});
test('exact vs brute force on deterministic small random graphs',()=>{
 let seed=27;const rng=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)%100)/100;
 for(let k=0;k<100;k++){
  const l={slots:Array.from({length:4},(_,i)=>({gap:i?' ':'',choices:['a','b','c']})),tail:''};
  const es=edgesFor(l),cost=es.map(()=>rng()),m=new Map(es.map((e,i)=>[JSON.stringify([e.t,e.p,e.w]),cost[i]]));
  let best=Infinity;
  function brute(t,p,c){if(t===4){best=Math.min(best,c);return}for(const w of ['a','b','c'])brute(t+1,w,c+m.get(JSON.stringify([t,p,w])))}
  brute(0,'',0);for(const method of ['viterbi','dijkstra','astar'])assert(Math.abs(decode(l,cost,method).cost-best)<1e-9);
 }
});
test('plain restoration and no silent pruning',()=>{
 const l=buildLattice('toi yeu',{core,converter,mode:'plain',lexicon:{toi:['tôi','tối'],yeu:['yêu']}});
 assert(l.slots[0].choices.includes('tôi'));assert.throws(()=>buildLattice('toi',{core,converter,mode:'plain',lexicon:{toi:['tôi','tối']},maxCandidates:1}));
 assert.throws(()=>decode(l,edgesFor(l).map(()=>-1)));assert(lexicalCost(edgesFor(l),{}).every(x=>x>=0));
});
