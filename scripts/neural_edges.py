"""Score edge candidates with the actual Student model and its pinned checkpoint."""
import argparse, hashlib, json, sys
from pathlib import Path
import torch
from torch.nn import functional as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'vendor'/'Student'))
from train import Student,T,V
p=argparse.ArgumentParser();p.add_argument('--manifest',required=True);a=p.parse_args()
path=Path(a.manifest);meta=json.loads(path.read_text());fp=meta['fingerprint']
lock=json.loads((ROOT/'upstreams.lock.json').read_text())
if fp!={'mode':'cvnss','converter_sha256':lock['converter_sha256'],'vocab':V,'context':T,'student_revision':lock['commits']['Student']}:raise ValueError('incompatible ABI')
w=(path.parent/meta['checkpoint']).resolve()
if w.parent!=path.parent.resolve() or hashlib.sha256(w.read_bytes()).hexdigest()!=meta['sha256']:raise ValueError('checkpoint integrity')
torch.set_num_threads(2);m=Student().float();m.load_state_dict(torch.load(w,map_location='cpu',weights_only=True),strict=True);m.trit(bool(meta.get('ternary_ste',False)));m.eval()
rows=json.load(sys.stdin)
if not isinstance(rows,list) or len(rows)>20000:raise ValueError('edge budget')
result=[]
with torch.no_grad():
    for start in range(0,len(rows),32):
        batch=rows[start:start+32];xs=[];ys=[]
        for row in batch:
            ids=row['ids'];offset=row['offset']
            if not 1<=offset<len(ids)<=T+1 or ids[0]!=283 or any(type(x)!=int or not 0<=x<285 for x in ids):raise ValueError('invalid edge tokens')
            xs.append(torch.tensor(ids[:-1]));ys.append(torch.tensor([-100]*(offset-1)+ids[offset:]))
        x=torch.nn.utils.rnn.pad_sequence(xs,batch_first=True,padding_value=285)
        y=torch.nn.utils.rnn.pad_sequence(ys,batch_first=True,padding_value=-100)
        ce=F.cross_entropy(m(x).transpose(1,2),y,reduction='none',ignore_index=-100)
        result.extend((ce.sum(1)/(y!=-100).sum(1)).tolist())
print(json.dumps(result,allow_nan=False))
