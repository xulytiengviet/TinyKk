import argparse,json,sys
from pathlib import Path
import torch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'vendor'/'Student'))
from infer import load_packed,generate
p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--ids',required=True);p.add_argument('--count',type=int,default=64);a=p.parse_args()
ids=json.loads(a.ids)
if not isinstance(ids,list) or not ids or ids[0]!=283 or any(type(i) is not int or not 0<=i<285 for i in ids) or not 1<=a.count<=128:raise ValueError('invalid token IDs or budget')
torch.set_num_threads(2)
m=load_packed(a.root)
print(json.dumps(generate(m,ids,a.count)))
