import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
const html=readFileSync(new URL('../index.html',import.meta.url),'utf8');
test('navigation and required sections',()=>{
 const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
 assert.equal(new Set(ids).size,ids.length);
 for(const name of ['intro','architecture','evaluation','applications','demo','demo-form','demo-input','demo-result','demo-lattice','usage','tradeoffs','ecosystem','vinano','license','terminal-form','output'])assert(ids.includes(name),name);
 for(const [,id] of html.matchAll(/href="#([^"]+)"/g))assert(ids.includes(id),id);
 for(const [,id] of html.matchAll(/data-copy="([^"]+)"/g))assert(ids.includes(id),id);
});
test('local assets and license',()=>{
 for(const p of ['style.css','app.js','icon.svg','demo.mjs','demo-core.mjs','kifa-search.mjs','KIFA-LICENSE.txt'])assert(existsSync(new URL(p,import.meta.url)));
 assert(readFileSync(new URL('../LICENSE',import.meta.url),'utf8').includes('Copyright (c) 2026 Long Ngo'));
 assert(html.includes('v1.0.0-rc1')&&html.includes('PENDING')&&html.includes('48002463551'));
 assert(!/<script[^>]*src="https?:/i.test(html));
});

test('ViNano compatibility panel distinguishes status and ABI',()=>{assert(html.includes('0,9568×')&&html.includes('1,1469×')&&html.includes('PASS ≥1,10× (pilot)')&&html.includes('48003175160')&&html.includes('T5 row-pack INT8 không phải VNN1 global-pack FP32'));});
