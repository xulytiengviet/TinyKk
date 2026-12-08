import {solve,CORPUS} from './demo-core.mjs';
const form=document.getElementById('demo-form'),input=document.getElementById('demo-input'),domain=document.getElementById('demo-domain'),mode=document.getElementById('demo-mode'),method=document.getElementById('demo-method'),context=document.getElementById('demo-context');
const result=document.getElementById('demo-result'),summary=document.getElementById('demo-summary'),lattice=document.getElementById('demo-lattice'),compare=document.getElementById('demo-compare'),error=document.getElementById('demo-error');
const el=(tag,text,cls)=>{const n=document.createElement(tag);n.textContent=text;if(cls)n.className=cls;return n;};
function run(){
 try{
  const r=solve(input.value,domain.value,mode.value,method.value,context.checked?1:0);
  error.textContent='';result.textContent=r.output;summary.textContent=r.slots.length+' đơn vị · '+r.pathCount+' đường đi · '+r.edges.length+' cạnh · cost '+r.cost.toFixed(3)+' · '+r.unknown+' đơn vị giữ nguyên (literal)';
  lattice.replaceChildren();
  r.slots.forEach((s,i)=>{const col=el('div','','demo-col');col.append(el('small',(i+1)+'. '+s.raw,'muted'));for(const w of s.choices)col.append(el('span',w,w===r.path[i]?'candidate chosen':'candidate'));lattice.append(col);});
  compare.replaceChildren();
  for(const [name,v] of Object.entries(r.comparisons)){const tr=document.createElement('tr');tr.append(el('td',name),el('td',v.cost.toFixed(6)),el('td',String(v.expanded)));compare.append(tr);}
 }catch(e){error.textContent=e.message;result.textContent='—';summary.textContent='';lattice.replaceChildren();compare.replaceChildren();}
}
form.addEventListener('submit',e=>{e.preventDefault();run();});
for(const x of [domain,mode,method,context])x.addEventListener('change',run);
const examples={warehouse:['kiem tra ton kho, ban go.','warehouse','plain'],furniture:['ban go','furniture','plain'],retail:['ban go','warehouse','plain'],home:['bat den phong khach','home','plain'],cvss:['lij hoal ed tizb','general','cvss']};
document.querySelectorAll('[data-demo]').forEach(b=>b.addEventListener('click',()=>{const [s,d,m]=examples[b.dataset.demo];input.value=s;domain.value=d;mode.value=m;context.checked=true;run();}));
document.getElementById('demo-corpus').textContent=Object.entries(CORPUS).map(([d,lines])=>d+' ('+lines.length+' câu):\n'+lines.join('\n')).join('\n\n');
run();
