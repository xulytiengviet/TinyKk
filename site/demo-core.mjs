// Browser-only educational demo. Uses exact pinned KiFa search; no neural weights.
import {search} from './kifa-search.mjs';
export const fold=s=>s.normalize('NFD').replace(/\p{M}/gu,'').replace(/đ/g,'d').replace(/Đ/g,'D').toLowerCase();
export const CORPUS=Object.freeze({
 warehouse:Object.freeze(['kiểm tra tồn kho','kiểm tra số lượng hàng','kiểm tra tồn kho trước khi bán hàng','bán gỗ cho khách','bán gỗ theo đơn hàng','bán hàng tại kho','cập nhật số lượng hàng','nhập hàng vào kho','xuất hàng cho khách','gửi phiếu nhập kho','đối chiếu số liệu tồn kho','kiểm tra đơn hàng','xử lý dữ liệu kho']),
 furniture:Object.freeze(['bàn gỗ trong phòng','bàn gỗ và ghế','bàn gỗ đặt cạnh cửa','bàn gỗ mới','kiểm tra bàn gỗ','đặt bàn trong phòng khách','bàn ăn bằng gỗ','ghế gỗ trong phòng']),
 home:Object.freeze(['bật đèn phòng khách','bật đèn phòng ngủ','tắt đèn phòng khách','mở cửa phòng khách','đóng cửa phòng ngủ','bật quạt trong phòng','tắt quạt trong phòng']),
 general:Object.freeze(['tôi yêu tiếng việt','học tiếng việt','xử lý dữ liệu','xử lí văn bản','hòa bình','hoà thuận','đọc văn bản','kiểm tra dữ liệu','bán hàng','bàn gỗ','tôi đi học','tôi đọc sách'])
});
const EXTRA=['kiếm','kiềm','kiệm','trà','trả','tôn','tốn','tổn','khô','khó','khổ','khỏ','bản','bạn','bán','bàn','ban','bãn','gõ','gỗ','gò','gó','gọ','bật','bắt','bạt','bát','đèn','đen','đến','phòng','phong','phỏng','phóng','khách','khác','khắc','tắt','tất','tát','tạt','lý','lí','hòa','hoà','tiếng','tyếng','ề','oet'];
const lex=new Map();
for(const w of [...Object.values(CORPUS).flatMap(x=>x.flatMap(s=>s.split(' '))),...EXTRA]){
 const key=fold(w);if(!lex.has(key))lex.set(key,new Set());lex.get(key).add(w);
}
// Small, explicitly bounded CVNSS examples from the pinned oracle; not a universal converter.
export const CVSS=Object.freeze({lij:Object.freeze(['lí','lý']),hoal:Object.freeze(['hòa','hoà']),ed:Object.freeze(['ề','oet']),tizb:Object.freeze(['tiếng','tyếng'])});
function fit(sentences){
 const uni=new Map(),bi=new Map(),tot=new Map();
 const inc=(m,k)=>m.set(k,(m.get(k)||0)+1);
 for(const line of sentences){let p='';for(const w of line.split(' ')){inc(uni,w);inc(bi,JSON.stringify([p,w]));inc(tot,p);p=w;}}
 return {uni,bi,tot};
}
const pooled=fit(Object.values(CORPUS).flat());
const byDomain=Object.fromEntries(Object.entries(CORPUS).map(([key,v])=>[key,fit(v)]));
const wordPattern=/^([("'“‘\[\{]*)([A-Za-z]+)([.,!?;:)"'”’\]\}…]*)$/u;
function cap(w,original){return original[0]===original[0].toUpperCase()?w[0].toUpperCase()+w.slice(1):w;}
function makeSlots(input,mode){
 const parts=input.match(/\s+|\S+/gu)||[],slots=[];let gap='';
 for(const raw of parts){
  if(/^\s+$/u.test(raw)){gap+=raw;continue}
  const m=wordPattern.exec(raw);let choices=[raw],literal=true,prefix='',suffix='';
  if(m){
   const [,a,w,b]=m;const lower=w.toLowerCase();
   if((w===lower||w===cap(lower,w))&&!(w.length>1&&w===w.toUpperCase())){
    const candidates=mode==='cvss'?(Object.hasOwn(CVSS,lower)?CVSS[lower]:[]):(lex.get(lower)||[]);
    if([...candidates].length){prefix=a;suffix=b;choices=[...new Set([w,...[...candidates].map(v=>cap(v,w))])];literal=false;}
   }
  }
  slots.push({raw,gap,prefix,suffix,choices,literal});gap='';
  if(slots.length>40||choices.length>32)throw new Error('Vượt ngân sách demo: tối đa 40 đơn vị, 32 ứng viên/đơn vị.');
 }
 return {slots,tail:gap};
}
export function solve(input,domain='warehouse',mode='plain',method='viterbi',contextWeight=1){
 if(typeof input!=='string'||!input.isWellFormed()||input.length>400||!input.trim())throw new Error('Nhập 1–400 ký tự Unicode hợp lệ.');
 if(!Object.hasOwn(byDomain,domain)||!['plain','cvss'].includes(mode)||!['viterbi','dijkstra','astar'].includes(method)||![0,1].includes(contextWeight))throw new Error('Cấu hình không hợp lệ.');
 const {slots,tail}=makeSlots(input,mode),stats=byDomain[domain],V=pooled.uni.size+1;
 const layers=slots.map(()=>new Map()),mins=slots.map(()=>Infinity),edges=[];
 function cost(p,w,literal){
  if(literal)return 0;
  const a=p.toLowerCase(),b=w.toLowerCase(),key=JSON.stringify([a,b]);
  const prob=(s)=>( (s.bi.get(key)||0)+.2 )/((s.tot.get(a)||0)+.2*V);
  const unigram=((pooled.uni.get(b)||0)+.2)/([...pooled.uni.values()].reduce((x,y)=>x+y,0)+.2*V);
  const pr=contextWeight ? .80*prob(stats)+.15*prob(pooled)+.05*unigram : unigram;
  // Prefer legitimate CVNSS inverse candidates over the raw literal in the explicit CVSS demo.
  return -Math.log(pr)+(mode==='cvss'&&Object.hasOwn(CVSS,b)?6:0);
 }
 for(let t=0;t<slots.length;t++){
  const s=slots[t],prev=t?slots[t-1].choices:[''];
  for(const p of prev){const list=[];for(const w of s.choices){const c=cost(p,w,s.literal);list.push({state:w,label:w,cost:c});edges.push({t,p,w,cost:c});mins[t]=Math.min(mins[t],c);}layers[t].set(p,list);}
 }
 const suffix=[...mins,0];for(let i=mins.length-1;i>=0;i--)suffix[i]+=suffix[i+1];
 const graph={start:'',length:slots.length,edges:(t,p)=>layers[t].get(p)||[],suffixLowerBounds:()=>suffix};
 const result=search(graph,method);
 const comparisons=Object.fromEntries(['viterbi','dijkstra','astar'].map(k=>{const r=search(graph,k);return [k,{cost:r.cost,expanded:r.expanded}]}));
 if(Object.values(comparisons).some(r=>Math.abs(r.cost-result.cost)>1e-9))throw Error('KiFa search disagreement');
 const output=slots.map((s,i)=>s.gap+s.prefix+result.path[i]+s.suffix).join('')+tail;
 return {output,path:result.path,cost:result.cost,expanded:result.expanded,slots,edges,comparisons,pathCount:slots.reduce((n,s)=>n*BigInt(s.choices.length),1n).toString(),unknown:slots.filter(s=>s.literal).length};
}
