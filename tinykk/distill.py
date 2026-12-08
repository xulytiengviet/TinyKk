"""Globally normalized finite-lattice distillation with internal byte teacher."""
from collections import Counter
import math
import torch
from .structured import partition
class ByteTeacher:
    def __init__(self,texts):
        self.count=Counter();self.total=Counter()
        for text in texts:
            p=256
            for w in text.encode('utf8'):
                self.count[p,w]+=1;self.total[p]+=1;p=w
    def score(self,p,w):
        b=p.encode('utf8');prev=b[-1] if b else 256;s=0.
        for x in w.encode('utf8'):
            s+=math.log((self.count[prev,x]+1)/(self.total[prev]+256));prev=x
        return s/max(1,len(w.encode('utf8')))
def teacher_energy(edges,scores,teacher):
    return scores.new_tensor([teacher.score(e['p'],e['w']) for e in edges])
def candidate_kd(edges,student,teacher):
    # KL(T||S) on the SAME finite set of paths, not token IDs.
    t=teacher_energy(edges,student,teacher).requires_grad_(True)
    zt=partition(edges,t)
    marg,=torch.autograd.grad(zt,t)
    return partition(edges,student)-zt.detach()+(marg.detach()*(t.detach()-student)).sum()
def suffixes(edges,scores):
    n=max(e['t'] for e in edges)+1;layers=[{} for _ in range(n+1)]
    layers[n]={e['w']:scores.new_zeros(()) for e in edges if e['t']==n-1}
    states={}
    for i,e in enumerate(edges):states.setdefault((e['t'],e['p']),[]).append(i)
    for t in range(n-1,-1,-1):
        for (layer,p),ix in states.items():
            if layer==t:
                terms=[scores[i]+layers[t+1][edges[i]['w']] for i in ix if edges[i]['w'] in layers[t+1]]
                if terms:layers[t][p]=torch.logsumexp(torch.stack(terms),0)
    return layers,states
def path_rl(edges,scores,gold,teacher=None,group=8):
    """Sample globally normalized CRF paths, REINFORCE group advantage.
    Internal byte teacher is a surrogate, not frontier cross-tokenizer OPD.
    """
    if group<2 or group>32:raise ValueError('rollout group')
    z=partition(edges,scores);layers,states=suffixes(edges,scores.detach())
    if teacher is not None:
        t=teacher_energy(edges,scores,teacher);zt=partition(edges,t)
    logs=[];rewards=[]
    for _ in range(group):
        p='';ixpath=[];r=0.
        for j,w in enumerate(gold):
            ix=[i for i in states[j,p] if edges[i]['w'] in layers[j+1]]
            prob=torch.stack([scores[i].detach()+layers[j+1][edges[i]['w']] for i in ix]).softmax(0)
            i=ix[int(torch.multinomial(prob,1))];ixpath.append(i);p=edges[i]['w'];r+=p==w
        lp=scores[ixpath].sum()-z;reward=r/len(gold)
        if teacher is not None:reward+=.1*float((t[ixpath].sum()-zt-lp.detach())/len(gold))
        logs.append(lp);rewards.append(reward)
    r=scores.new_tensor(rewards);adv=(r-r.mean())/r.std(unbiased=False).clamp_min(1e-8)
    return -(torch.stack(logs)*adv.detach()).mean()
