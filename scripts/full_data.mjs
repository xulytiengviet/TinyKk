// v0.4: streaming verified Vcorplus -> fixed-width uint16 shards (ABI 1).
import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';
import {createGunzip} from 'node:zlib';import {createInterface} from 'node:readline';
import {createRequire} from 'node:module';import {openCore,graph,covers,encodeEnvelope,decodeEnvelope} from '../core/universal.mjs';
const [root,out,converterPath,mode='cvnss',limitRaw='0',contextRaw='256']=process.argv.slice(2);
const limit=Number(limitRaw),context=Number(contextRaw);
if(!root||!out||!converterPath||!['cvnss','unicode'].includes(mode)||!Number.isSafeInteger(limit)||limit<0||!Number.isInteger(context)||context<16||context>1024)throw Error('usage: full_data.mjs root out converter cvnss|unicode [rows_per_split=0] [context=256]');
const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const hashFile=async p=>{const h=crypto.createHash('sha256');for await(const b of fs.createReadStream(p))h.update(b);return h.digest('hex')};
const manifestFile=path.join(root,'manifest.json'),raw=fs.readFileSync(manifestFile),m=JSON.parse(raw),{core,converter}=openCore(converterPath);
process.env.CVNSS_CONVERTER=path.resolve(converterPath);delete process.env.PROTECTED_TERMS;
const {encode,decode}=createRequire(import.meta.url)('../vendor/Student/prepare.cjs');
fs.mkdirSync(out,{recursive:false});
const stats={},lex=new Map(),maxKeys=100000,lexOmitted=0;let omitted=0;
for(const split of ['train','validation','test']){
 const dst=path.join(out,split+'.u16'),fd=fs.openSync(dst,'wx');
 const s=stats[split]={rows:0,windows:0,tokens:0,bytes:0,words:0,attempted:0,covered:0,ambiguous:0,budget_refused:0,lossless:0,shards_verified:0};
 try{
 for(const e of m.files.filter(x=>x.path.startsWith(split+'/'))){
  if(limit&&s.rows>=limit)break;
  const p=path.resolve(root,e.path);if(!p.startsWith(path.resolve(root)+path.sep)||await hashFile(p)!==e.sha256)throw Error('shard integrity '+e.path);
  s.shards_verified++;let n=0;const plainHash=crypto.createHash('sha256'),stream=fs.createReadStream(p).pipe(createGunzip());
  stream.on('data',b=>plainHash.update(b));
  const reader=createInterface({input:stream,crlfDelay:Infinity});
  for await(const line of reader){
   if(limit&&s.rows>=limit)break;
   if(line.length>1000000)throw Error('record budget');
   const r=JSON.parse(line);
   if(r.split!==split||typeof r.text!=='string'||!r.text.isWellFormed()||sha(r.text)!==r.id||!r.doc_id||!r.source||!r.url||!r.license||r.attribution==null)throw Error('row provenance');
   const x=mode==='cvnss'?encode(r.text).ids:[283,...Array.from(Buffer.from(r.text),b=>b+27),284];
   if(mode==='cvnss'&&decode(x)!==r.text)throw Error('codec identity');
   s.rows++;n++;s.tokens+=x.length-1;s.bytes+=Buffer.byteLength(r.text);s.words+=r.words;
   for(let i=0;i<x.length-1;i+=context){const a=x.slice(i,i+context+1),b=Buffer.alloc((context+1)*2);for(let j=0;j<=context;j++)b.writeUInt16LE(a[j]??285,j*2);fs.writeSync(fd,b);s.windows++}
   const spans=core.analyze(r.text).spans;
   if(split==='train')for(const z of spans){if(z.kind!=='syllable')continue;const w=z.raw.toLowerCase().normalize('NFC'),k=w.normalize('NFD').replace(/\p{M}/gu,'').replace(/đ/g,'d');if(!/^[a-z]+$/.test(k))continue;
     if(!lex.has(k)){if(lex.size>=maxKeys){omitted++;continue}lex.set(k,new Map())}const a=lex.get(k);if(!a.has(w)&&a.size>=64){omitted++;continue}a.set(w,(a.get(w)||0)+1)}
   // Bounded audit on initial rows, not a population-quality estimate.
   if(s.attempted<256){const words=spans.filter(z=>z.kind!=='separator').slice(0,5);if(words.length){
    const end=words.at(-1).end,phrase=r.text.slice(0,end);s.attempted++;
    const env=encodeEnvelope(phrase,core);if(decodeEnvelope(env)===phrase)s.lossless++;
    const code=core.analyze(phrase).cvss;
    try{const l=graph(code,{core,converter});if(covers(l,phrase,core))s.covered++;if(l.slots.some(z=>z.choices.length>1))s.ambiguous++}catch(err){if(!/budget/.test(err.message))throw err;s.budget_refused++}
   }}
  }
  if(!limit||s.rows<limit){if(n!==e.rows||plainHash.digest('hex')!==e.jsonl_sha256)throw Error('decompressed shard mismatch '+e.path)}
 }
 }finally{fs.closeSync(fd)}
 if(!limit&&(s.rows!==m.by_split[split].records||s.words!==m.by_split[split].words))throw Error('split totals mismatch');
 s.sha256=await hashFile(dst);
}
const lexicon=Object.fromEntries([...lex].map(([k,v])=>[k,[...v].sort((a,b)=>b[1]-a[1]||(a[0]<b[0]?-1:1)).slice(0,63).map(x=>x[0])]));
fs.writeFileSync(path.join(out,'lexicon.json'),JSON.stringify(lexicon));
const report={schema:'tinykk.tokens/1',mode,context,source_manifest_sha256:sha(raw),converter_sha256:await hashFile(converterPath),limited:limit>0,lexicon_keys:lex.size,lexicon_omissions:omitted,splits:stats};
fs.writeFileSync(path.join(out,'manifest.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report));
