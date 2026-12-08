import test from 'node:test';import assert from 'node:assert/strict';
import {openCore,graph,encodeEnvelope,decodeEnvelope,covers,edgesFor,decode} from '../core/universal.mjs';
const {core,converter}=openCore('vendor/B27/cvnss.cjs');
test('case, literal, candidates, protected span',()=>{
 const l=graph('Lij hoal AI https://example.org/a',{core,converter});
 assert(l.slots[0].choices.includes('Lý'));assert(l.slots[0].choices.includes('Lij'));assert(l.slots[1].choices.includes('hoà'));
 assert(covers(l,'Lý hoà AI https://example.org/a',core));
 assert.deepEqual(l.slots[2].choices,['AI']);assert.deepEqual(l.slots[3].choices,['https://example.org/a']);
 const costs=edgesFor(l).map(e=>['Lý','hoà','AI','https://example.org/a'].includes(e.w)?0:1);
 for(const k of ['viterbi','dijkstra','astar'])assert.equal(decode(l,costs,k).text,'Lý hoà AI https://example.org/a');
});
test('lossless envelope fuzz including unicode, mixed case, control, NFD',()=>{
 let seed=27;const atoms=['lí','lý','Đặng','hoà','Hòa','AI','🌱','\t','\n',' ','e\u0301','\uFEFF','https://x.io/a','\u0000','𐍈'];
 for(let n=0;n<1000;n++){let s='';for(let j=0;j<10;j++){seed=(Math.imul(seed,1664525)+1013904223)>>>0;s+=atoms[seed%atoms.length]}assert.equal(decodeEnvelope(encodeEnvelope(s,core)),s)}
 assert.throws(()=>graph('\uD800',{core,converter}));
});
test('plain and optional phonetic candidates; fail closed',()=>{
 const l=graph('toi',{core,converter,mode:'plain',lexicon:{toi:['tôi','tối']},phonetic:{toi:['tỏi','tội']}});
 assert(l.slots[0].choices.includes('tôi'));assert(l.slots[0].choices.includes('tỏi'));
 assert.throws(()=>graph('toi',{core,converter,mode:'plain',lexicon:{toi:['tôi']},maxCandidates:1}));
});
