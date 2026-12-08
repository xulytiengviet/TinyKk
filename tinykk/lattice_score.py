"""Local inference scoring for KiFa adapter. No remote model loading."""
import argparse,json,sys
from pathlib import Path
import torch
from .model import TinyKk
from .structured import Ranker
from .lattice_train import neural
def main():
    p=argparse.ArgumentParser();p.add_argument('--checkpoint',type=Path,required=True);p.add_argument('--ranker',type=Path,required=True);a=p.parse_args()
    for f in (a.checkpoint,a.ranker):
        if not f.is_file() or f.stat().st_size>2_000_000_000:raise ValueError('local checkpoint limit')
    torch.set_num_threads(2);cp=torch.load(a.checkpoint,map_location='cpu',weights_only=True);fp=cp['fingerprint']
    m=TinyKk(fp['profile'],64);m.load_state_dict(cp['model'],strict=True);m.quantize(fp['qat'],fp['qat']);m.eval()
    ranker=Ranker();ranker.load_state_dict(torch.load(a.ranker,map_location='cpu',weights_only=True));ranker.eval()
    es=json.load(sys.stdin)
    if not isinstance(es,list) or len(es)>2000:raise ValueError('edge budget')
    for e in es:
        x=e['ids'];k=e['offset']
        if not 1<=k<len(x)<=65 or any(type(i)!=int or not 0<=i<=284 for i in x) or not all(isinstance(e[t],str) and len(e[t])<=8192 for t in ('p','w')):raise ValueError('edge schema')
    if not es:print('[]');return
    with torch.no_grad():
        z=torch.cat([neural(m,es[i:i+32])+ranker(es[i:i+32]) for i in range(0,len(es),32)])
    print(json.dumps(z.tolist(),allow_nan=False))
if __name__=='__main__':main()
