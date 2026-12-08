// Reproducible extraction from SHA-pinned public B27 oracle. No execution of unknown source.
import fs from 'node:fs';import crypto from 'node:crypto';import {createRequire} from 'node:module';import {resolve} from 'node:path';import {spawnSync} from 'node:child_process';
const file=resolve(process.argv[2]||'vendor/B27/cvnss.cjs'),raw=fs.readFileSync(file),hash=crypto.createHash('sha256').update(raw).digest('hex');
if(hash!=='8137cdf0949444f5e7cec215befc9391d768701c9dafc5f93adcf3d0e58ba708')throw Error('oracle hash');
const names=['BASE_ROWS','PATCH_54','PATCH_56','INITIAL_PAIRS','BASE_VOWEL_GROUPS','LEGACY_FORWARD_ALIASES','CANONICAL_PREFERRED','CRITICAL_COLLISIONS'];
const data={schema:'tinykk.cvnss-rules/1',converter_sha256:hash};
for(const name of names)data[name]=JSON.parse(raw.toString('utf8').match(new RegExp('const '+name+' = Object\\.freeze\\(([\\s\\S]*?)\\);'))[1]);
const expected=JSON.stringify(data)+'\n';
if(fs.readFileSync(new URL('../tinykk/cvnss_rules.v1.json',import.meta.url),'utf8')!==expected)throw Error('frozen rule drift');
const c=createRequire(import.meta.url)(file);if(!c.selfTest().ok)throw Error('oracle selftest');
const child=spawnSync(process.env.PYTHON||'python',['-m','tinykk.linguistic','--inventory'],{encoding:'utf8',maxBuffer:32*1024*1024});
if(child.status!==0)throw Error(child.stderr||child.error?.message||'inventory failed');
const rows=JSON.parse(child.stdout);let checked=0;
for(const [w,cvn,cvss] of rows){const r=c.fromCqn(w);if(r.cvn!==cvn||r.cvss!==cvss)throw Error('forward mismatch '+JSON.stringify([w,cvn,cvss,r]));checked++}
for(const [code,variants] of Object.entries(data.CRITICAL_COLLISIONS)){
 const a=c.inspectWord(code);if(!a.critical||variants.some(w=>!a.candidates.includes(w)))throw Error('critical drift');
}
console.log(JSON.stringify({oracle_sha256:hash,oracle_tests:c.selfTest().tests,inventory_forward_parity:checked,ambiguity_groups:c.audit().ambiguityGroups,critical_groups:c.audit().criticalCollisionGroups}));
