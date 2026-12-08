"""Sequence-level RLVR on a bounded first-order CVNSS candidate lattice.

The neural policy normalizes outgoing candidate scores per state. It samples complete
paths, uses mean exact surface-slot reward, and optimizes a clipped path likelihood
ratio. This is not full-vocabulary autoregressive RL.
"""
import torch
from torch.nn import functional as F

def edge_scores(model,edges,device):
    xs=[];ys=[]
    for e in edges:
        ids=e['ids'];offset=e['offset']
        if not 1<=offset<len(ids)<=257:raise ValueError('edge shape')
        xs.append(torch.tensor(ids[:-1]));ys.append(torch.tensor([-100]*(offset-1)+ids[offset:]))
    x=torch.nn.utils.rnn.pad_sequence(xs,batch_first=True,padding_value=285).to(device)
    y=torch.nn.utils.rnn.pad_sequence(ys,batch_first=True,padding_value=-100).to(device)
    ce=F.cross_entropy(model(x).transpose(1,2),y,reduction='none',ignore_index=-100)
    return -ce.sum(1)/(y!=-100).sum(1)

def lattice_step(model,row,opt,device):
    edges=row['edges'];gold=row['gold']
    if not 1<=len(edges)<=128 or not 1<=len(gold)<=128:raise ValueError('lattice limits')
    outgoing={}
    for i,e in enumerate(edges):outgoing.setdefault((e['t'],e['p']),[]).append(i)
    def logprob(scores,path):
        p='';total=scores.new_zeros(())
        for t,i in enumerate(path):
            ix=outgoing[t,p];total=total+scores[ix].log_softmax(0)[ix.index(i)];p=edges[i]['w']
        return total
    with torch.no_grad():
        old=edge_scores(model,edges,device);paths=[];rewards=[]
        for _ in range(8):
            p='';path=[];correct=0
            for t,g in enumerate(gold):
                ix=outgoing[t,p];i=ix[int(torch.multinomial(old[ix].softmax(0),1))]
                p=edges[i]['w'];path.append(i);correct+=p==g
            paths.append(path);rewards.append(correct/len(gold))
        old_log=torch.stack([logprob(old,p) for p in paths])
        r=torch.tensor(rewards,device=device);sd=r.std(unbiased=False)
        advantage=(r-r.mean())/sd if sd>1e-8 else torch.zeros_like(r)
    for _ in range(2):
        scores=edge_scores(model,edges,device);new=torch.stack([logprob(scores,p) for p in paths])
        ratio=(new-old_log).clamp(-20,20).exp()
        loss=-torch.minimum(ratio*advantage,ratio.clamp(.8,1.28)*advantage).mean()
        if not torch.isfinite(loss):raise RuntimeError('nonfinite lattice loss')
        opt.zero_grad();loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True);opt.step()
    return float(r.mean())
