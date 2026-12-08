// v0.3: explicit lossless envelope vs contextual inference. No silent pruning.
import {fold,openCore,decode,edgesFor} from './lattice.mjs';
export {openCore,decode,edgesFor};
const letters=/^[\p{L}\p{M}]+$/u;
const cap=s=>s[0]?.toUpperCase()+s.slice(1);
function caseMap(raw,w){return raw===raw.toLowerCase()?w:raw===raw.toUpperCase()?w.toUpperCase():cap(w)}
export function encodeEnvelope(text,core){
 if(typeof text!=='string'||!text.isWellFormed()||text.length>8192)throw Error('invalid Unicode');
 const spans=core.analyze(text).spans;
 return {schema:'tinykk.lossless/1',parts:spans.map(s=>({raw:s.raw,code:s.kind==='syllable'?s.cvss:s.raw,kind:s.kind}))};
}
export function decodeEnvelope(obj){
 if(obj?.schema!=='tinykk.lossless/1'||!Array.isArray(obj.parts)||obj.parts.length>8192)throw Error('invalid envelope');
 const s=obj.parts.map(p=>{if(typeof p.raw!=='string'||!p.raw.isWellFormed())throw Error('invalid part');return p.raw}).join('');
 if(s.length>8192)throw Error('envelope budget');return s;
}
export function graph(text,{core,converter,mode='cvss',lexicon={},phonetic={},protectedTerms=[],maxSlots=128,maxCandidates=64}){
 if(typeof text!=='string'||!text.isWellFormed()||text.length>8192||!['cvss','plain','cqn'].includes(mode))throw Error('invalid input');
 if(!Number.isInteger(maxSlots)||maxSlots<1||maxSlots>128||!Number.isInteger(maxCandidates)||maxCandidates<1||maxCandidates>64)throw Error('invalid budget');
 const protectedSet=new Set(protectedTerms),slots=[];let gap='';
 for(const s of core.analyze(text,{source:mode==='cvss'?'cvss':'cqn'}).spans){
  if(s.kind==='separator'){gap+=s.raw;continue}
  const raw=s.raw,nfc=raw.normalize('NFC'),lower=nfc.toLowerCase(),m=new Map([[raw,['literal']]]);
  const add=(w,source)=>{if(typeof w!=='string'||!letters.test(w)||w.length>64)return;const x=caseMap(nfc,w.toLowerCase());const a=m.get(x)||[];if(!a.includes(source))a.push(source);m.set(x,a)};
  const eligible=letters.test(nfc)&&nfc.length<=64&&!protectedSet.has(raw)&&!protectedSet.has(nfc)&&!(nfc===nfc.toUpperCase()&&nfc.length>1)&&[lower,cap(lower)].includes(nfc);
  if(eligible&&mode==='cvss'&&/^[a-z]+$/.test(lower)){
    const info=converter.inspectWord(lower,'cvss');
    for(const w of [info.selected,...info.candidates])if(typeof w==='string'&&converter.fromCqn(w.toLowerCase()).cvss===lower)add(w,'cvss');
  }
  if(eligible&&mode==='plain'&&/^[a-z]+$/.test(lower)){
    for(const [dict,tag] of [[lexicon,'lexicon'],[phonetic,'phonetic']]){
      const vals=Object.hasOwn(dict,lower)?dict[lower]:[];
      if(!Array.isArray(vals)||vals.length>4096)throw Error('candidate dictionary budget');
      for(const w of vals)if(typeof w==='string'&&(tag==='phonetic'||fold(w)===lower))add(w,tag);
    }
  }
  if(m.size>maxCandidates||slots.length>=maxSlots)throw Error('candidate budget exceeded');
  slots.push({raw,gap,choices:[...m.keys()],provenance:Object.fromEntries(m),kind:m.size>1?mode:'literal'});gap='';
 }
 return {slots,tail:gap,mode};
}
export function covers(l,target,core){
 const words=core.analyze(target).spans.filter(s=>s.kind!=='separator').map(s=>s.raw);
 return words.length===l.slots.length&&words.every((w,i)=>l.slots[i].choices.includes(w))&&l.slots.map((s,i)=>s.gap+words[i]).join('')+l.tail===target;
}
