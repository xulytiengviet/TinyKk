const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),lock=require('../upstreams.lock.json');
const converter=path.resolve(process.env.CVNSS_CONVERTER||path.join(root,'private/converter.cjs'));
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const mode=process.argv[4]||'cvnss';assert(['cvnss','unicode'].includes(mode));
let c,encode,decode;
if(mode==='cvnss'){
  assert.equal(sha(converter),lock.converter_sha256,'converter hash mismatch');
  process.env.CVNSS_CONVERTER=converter;
  c=require(converter);assert(c.selfTest().ok);
  ({encode,decode}=require('../vendor/Student/prepare.cjs'));
}
const source=process.argv[2]||path.join(root,'data/smoke.jsonl'),out=process.argv[3]||path.join(root,'runs/prepared');
const raw=s=>Array.from(Buffer.from(s),b=>b+27);
function ids(s){assert.equal(typeof s,'string');assert(s.isWellFormed());if(mode==='unicode')return [283,...raw(s),284];
  const t=encode(s).ids;assert.equal(decode(t),s,'roundtrip failure');return t}
const seen=new Map(),groups=new Map(),data={train:[],dev:[],test:[]};
for(const line of fs.readFileSync(source,'utf8').split(/\r?\n/).filter(x=>x.trim())){
  const r=JSON.parse(line);assert(Object.hasOwn(data,r.split));assert(['cpt','sft','long','choice'].includes(r.kind));assert(['vi','en','multi'].includes(r.lang));assert(typeof r.source==='string'&&r.source.trim()&&typeof r.group==='string'&&r.group.trim());
  assert(['CC0-1.0','CC-BY-4.0','CC-BY-SA-4.0','MIT','Apache-2.0'].includes(r.license),'license requires explicit review');
  if(groups.has(r.group))assert.equal(groups.get(r.group),r.split,'group leakage');groups.set(r.group,r.split);
  const text=r.kind==='cpt'?r.text:r.prompt;assert(typeof text==='string'&&text.trim());
  const key=text.normalize('NFC').toLowerCase().replace(/\s+/g,' ').trim();assert(!seen.has(key),'duplicate text/prompt');seen.set(key,r.split);
  let t,mask,prefix=null;
  if(r.kind==='cpt'){t=ids(text);mask=t.map((_,i)=>i>0)}
  else {assert(typeof r.answer==='string'&&r.answer.trim());if(r.kind==='choice')assert(/^[ABC]$/.test(r.answer));
    prefix=ids('Hỏi: '+r.prompt+'\nĐáp: ').slice(0,-1);
    const suffix=ids(r.answer).slice(1);
    t=[...prefix,...suffix];mask=t.map((_,i)=>i>=prefix.length);
    if(r.kind==='choice')assert.equal(suffix[0],r.answer.charCodeAt(0)+27);
  }
  assert(t.length<=257,'document must be pre-chunked; do not truncate answer');
  data[r.split].push({...r,ids:t,mask,prefix,bytes:Buffer.byteLength(text)});
}
for(const split of Object.keys(data))assert(data[split].length,'empty '+split);
fs.mkdirSync(out,{recursive:true});fs.writeFileSync(path.join(out,'dataset.json'),JSON.stringify({mode,converter_sha256:mode==='cvnss'?sha(converter):null,input_sha256:sha(source),data}));
console.log(JSON.stringify({mode,splits:Object.fromEntries(Object.entries(data).map(([k,v])=>[k,v.length])),converter:c?c.audit():null}));
