"""CPU-first, mmap epochs, adaptive within-corpus replay and resumable checkpoints."""
import argparse, hashlib, json, math, os, random, time
from pathlib import Path
import numpy as np
import torch
from torch.nn import functional as F
from .model import TinyKk,PROFILES
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for x in iter(lambda:f.read(1<<20),b''):h.update(x)
    return h.hexdigest()
class Corpus:
    def __init__(self,root,split,meta):
        self.context=meta['context'];self.n=meta['splits'][split]['windows'];p=root/(split+'.u16')
        if not self.n or p.stat().st_size!=self.n*(self.context+1)*2 or sha(p)!=meta['splits'][split]['sha256']:raise ValueError('shard integrity')
        self.data=np.memmap(p,dtype='<u2',mode='r',shape=(self.n,self.context+1))
    def batch(self,ix):
        a=torch.from_numpy(np.array(self.data[ix],dtype=np.int64))
        if int(a.max())>285:raise ValueError('invalid token')
        return a[:,:-1],a[:,1:].masked_fill(a[:,1:]==285,-100)
def ce(model,b):
    x,y=b
    return F.cross_entropy(model(x).transpose(1,2),y,ignore_index=-100)
def permutation(n,epoch,seed):
    rng=random.Random(seed+epoch);a=rng.randrange(1,n+1)
    while math.gcd(a,n)!=1:a=a%n+1
    return a,rng.randrange(n)
@torch.no_grad()
def evaluate(m,c,limit=32):
    m.eval();total=n=0
    for i in range(min(c.n,limit)):
        x,y=c.batch([i]);total+=float(F.cross_entropy(m(x).transpose(1,2),y,ignore_index=-100,reduction='sum'));n+=int((y!=-100).sum())
    m.train();return total/n
def atomic_save(obj,p):
    tmp=p.with_suffix('.tmp');torch.save(obj,tmp);os.replace(tmp,p)
def main():
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--profile',choices=PROFILES,default='nano');p.add_argument('--epochs',type=int,default=1);p.add_argument('--max-steps',type=int,default=0);p.add_argument('--batch',type=int,default=2);p.add_argument('--seed',type=int,default=27);p.add_argument('--threads',type=int,default=2);p.add_argument('--resume',action='store_true');p.add_argument('--qat',action='store_true');p.add_argument('--save-every',type=int,default=100);a=p.parse_args()
    if min(a.epochs,a.batch,a.threads,a.save_every)<1 or a.batch>16 or a.threads>16 or a.max_steps<0:raise ValueError('budget')
    torch.set_num_threads(a.threads);torch.manual_seed(a.seed);torch.use_deterministic_algorithms(True)
    meta=json.loads((a.data/'manifest.json').read_text());context=meta['context']
    if meta['schema']!='tinykk.tokens/1' or not 16<=context<=1024:raise ValueError('data ABI')
    train=Corpus(a.data,'train',meta);dev=Corpus(a.data,'validation',meta);test=Corpus(a.data,'test',meta)
    model=TinyKk(a.profile,context);model.quantize(a.qat,a.qat)
    opt=torch.optim.AdamW(model.parameters(),lr=3e-4,foreach=False)
    a.out.mkdir(parents=True,exist_ok=a.resume);cp=a.out/'resume.pt'
    fp={'profile':a.profile,'seed':a.seed,'batch':a.batch,'qat':a.qat,'threads':a.threads,'data':sha(a.data/'manifest.json'),'abi':1}
    epoch=cursor=steps=targets=0;beta=.1;initial=evaluate(model,dev);best=initial
    if a.resume:
        # Local trusted checkpoint only; weights_only blocks arbitrary pickle globals.
        if not cp.is_file() or cp.stat().st_size>2_000_000_000:raise ValueError('checkpoint budget')
        state=torch.load(cp,map_location='cpu',weights_only=True)
        if state['fingerprint']!=fp:raise ValueError('resume ABI')
        model.load_state_dict(state['model'],strict=True);opt.load_state_dict(state['optimizer']);torch.set_rng_state(state['rng'])
        epoch,cursor,steps,targets,beta,initial,best=[state[k] for k in ('epoch','cursor','steps','targets','beta','initial','best')]
    def save():
        atomic_save(dict(fingerprint=fp,model=model.state_dict(),optimizer=opt.state_dict(),rng=torch.get_rng_state(),epoch=epoch,cursor=cursor,steps=steps,targets=targets,beta=beta,initial=initial,best=best),cp)
    start=time.monotonic();budget=a.max_steps;performed=0
    while epoch<a.epochs and (not budget or performed<budget):
        mult,offset=permutation(train.n,epoch,a.seed)
        stop=min(train.n,cursor+a.batch);ix=[(mult*i+offset)%train.n for i in range(cursor,stop)]
        batch=train.batch(ix);obj=ce(model,batch);targets+=int((batch[1]!=-100).sum())
        # Replay earlier windows from same train split; not multilingual replay.
        if cursor:
            j=random.Random(a.seed+steps).randrange(cursor);rb=train.batch([(mult*j+offset)%train.n]);obj=(1-beta)*obj+beta*ce(model,rb)
        if not torch.isfinite(obj):raise RuntimeError('nonfinite loss')
        opt.zero_grad(set_to_none=True);obj.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1,error_if_nonfinite=True);opt.step()
        cursor=stop;steps+=1;performed+=1
        if cursor==train.n:epoch+=1;cursor=0
        if steps%a.save_every==0 or cursor==0:
            v=evaluate(model,dev);beta=min(.5,beta+.05) if v>best+.05 else max(.05,beta-.02);best=min(v,best);save()
    save()
    report={'schema':1,'profile':a.profile,'parameters':model.parameter_count,'context':context,'steps':steps,'completed_epochs':epoch,'cursor':cursor,'primary_targets':targets,'train_windows':train.n,'data_limited':meta['limited'],'dev_initial_nll':initial,'dev_nll':evaluate(model,dev),'test_probe_nll':evaluate(model,test),'evaluation_limit_windows':32,'checkpoint_sha256':sha(cp),'seconds_this_run':time.monotonic()-start,'replay_weight':beta,'qat':a.qat}
    (a.out/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
if __name__=='__main__':main()
