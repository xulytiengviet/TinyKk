import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {decode,forwardBackward} from '../vendor/kifa/src/hmm.js';
import {toTrits,fromTrits} from '../vendor/TriNet/trinet/tokens.mjs';
import {normalize,penalty} from '../vendor/VAI/src/core.mjs';
const require=createRequire(import.meta.url);
const b=require('../vendor/B27/b27.cjs');
for(let i=0;i<27;i++){assert.deepEqual(b.trits(i),toTrits(i));assert.equal(fromTrits(toTrits(i)),i)}
const text=Buffer.from('Tôi yêu tiếng Việt.\nAI, GIS, UTF-8 🌱');
assert.deepEqual(b.decompress(b.compress(text)),text);
const obs=[-1,-1,-1,0,-1,-1,1,1,1];const v=decode(obs);assert.equal(v.path.length,obs.length);const fb=forwardBackward(obs);assert(fb);
assert.deepEqual(normalize([1,1,1]),[0,0,0]);assert.equal(penalty(10,true,-2.5),-2.5);
console.log(JSON.stringify({b27_trinet_parity:27,b27_roundtrip:true,kifa_path:v.path,kifa_cost:v.cost,vai_advantage:true}));
