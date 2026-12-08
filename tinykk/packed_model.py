"""End-to-end hybrid inference: native T5 linear kernels + Torch non-linear ops."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import torch
from torch import nn
from .model import TinyKk,Linear
from .native import Native,pack_rows
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def export(model,out):
    out.mkdir(parents=True,exist_ok=False);arrays={};meta={}
    for name,w in model.state_dict().items():
        layer=model.get_submodule(name.rsplit('.',1)[0]);a=w.detach().float().cpu()
        if isinstance(layer,Linear):
            scale=float(a.abs().mean().clamp_min(1e-8));q=(a/scale).round().clamp(-1,1).to(torch.int8).numpy()
            arrays[name]=pack_rows(q);meta[name]={'format':'row-t5','shape':list(a.shape),'scale':scale}
        else:arrays[name]=a.numpy();meta[name]={'format':'f32','shape':list(a.shape)}
    np.savez(out/'weights.npz',**arrays)
    manifest={'schema':'tinykk.packed/1','profile':model.profile,'context':model.context,'tensors':meta,'sha256':digest(out/'weights.npz'),'payload_bytes':sum(a.nbytes for a in arrays.values())}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2));return manifest
class NativeLinear(nn.Module):
    def __init__(self,p,shape,scale,native):
        super().__init__();self.p=p;self.shape=shape;self.scale=scale;self.native=native
    def forward(self,x):
        a=x.detach().cpu().numpy();y=np.stack([self.native.matvec(self.p,r,self.shape[1],self.scale) for r in a.reshape(-1,self.shape[1])])
        return torch.from_numpy(y.reshape(*a.shape[:-1],self.shape[0]))
def load(root,lib):
    meta=json.loads((root/'manifest.json').read_text());p=root/'weights.npz'
    if meta['schema']!='tinykk.packed/1' or p.stat().st_size>1_000_000_000 or digest(p)!=meta['sha256']:raise ValueError('model integrity')
    # Trusted local exported NPZ; do not accept untrusted zip archives as remote input.
    native=Native(lib)
    with torch.device('meta'):m=TinyKk(meta['profile'],meta['context'])
    expected=m.state_dict();other={}
    with np.load(p,allow_pickle=False) as z:
        if set(z.files)!=set(expected) or set(meta['tensors'])!=set(expected):raise ValueError('model tensors')
        for name,w in expected.items():
            layerName=name.rsplit('.',1)[0];layer=m.get_submodule(layerName);d=meta['tensors'][name];a=z[name]
            if d['shape']!=list(w.shape):raise ValueError('shape')
            if isinstance(layer,Linear):
                rows,cols=w.shape;scale=d['scale']
                if d['format']!='row-t5' or a.dtype!=np.uint8 or a.shape!=(rows,(cols+4)//5) or not np.isfinite(scale) or scale<=0 or np.any(a>=243):raise ValueError('packed tensor')
                m.set_submodule(layerName,NativeLinear(a,[rows,cols],scale,native))
            else:
                if d['format']!='f32' or a.dtype!=np.float32 or a.shape!=tuple(w.shape) or not np.isfinite(a).all():raise ValueError('float tensor')
                other[name]=torch.from_numpy(a.copy())
    m.load_state_dict(other,strict=True,assign=True);return m.eval()
def main():
    p=argparse.ArgumentParser();p.add_argument('--checkpoint',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--lib',required=True);a=p.parse_args()
    torch.set_num_threads(2);cp=torch.load(a.checkpoint,map_location='cpu',weights_only=True);m=TinyKk(cp['fingerprint']['profile'],64);m.load_state_dict(cp['model']);m.quantize(True,True);m.eval()
    meta=export(m,a.out);native=load(a.out,a.lib);x=torch.tensor([[283,30,31,32]])
    with torch.no_grad():err=float((m(x)-native(x)).abs().max())
    report={'payload_bytes':meta['payload_bytes'],'parameters':m.parameter_count,'logit_max_abs_error':err,'runtime':'native scalar T5/INT8 linear, Torch other ops'}
    if err>1e-3:raise RuntimeError('native logit parity')
    (a.out/'report.json').write_text(json.dumps(report));print(json.dumps(report))
if __name__=='__main__':main()
