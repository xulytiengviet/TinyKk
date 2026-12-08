const path=require('node:path'),fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const mode=process.argv[2],op=process.argv[3],value=process.argv[4];
assert(['cvnss','unicode'].includes(mode)&&['encode','decode'].includes(op)&&typeof value==='string');
let codec;
if(mode==='cvnss'){
 const p=path.resolve(process.env.CVNSS_CONVERTER||path.join(__dirname,'../private/converter.cjs'));
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex'),require('../upstreams.lock.json').converter_sha256);
 process.env.CVNSS_CONVERTER=p;codec=require('../vendor/Student/prepare.cjs');
}
if(op==='encode'){
 assert(value.isWellFormed());const ids=codec?codec.encode(value).ids:[283,...Array.from(Buffer.from(value),b=>b+27),284];
 if(codec)assert.equal(codec.decode(ids),value);console.log(JSON.stringify(ids));
}else{
 const ids=JSON.parse(value);assert(Array.isArray(ids)&&ids[0]===283&&ids.every(i=>Number.isInteger(i)&&i>=0&&i<=284));
 if(codec)console.log(codec.decode(ids));else{
 const bytes=ids.slice(1);if(bytes.at(-1)===284)bytes.pop();assert(bytes.every(i=>i>=27&&i<283));
 console.log(new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(Uint8Array.from(bytes,i=>i-27)));
 }
}
