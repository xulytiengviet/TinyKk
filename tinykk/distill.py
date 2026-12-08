"""Teacher-free alternative: internal Unicode byte-count teacher.
Not external LLM OPD. Scores on student-sampled candidate paths, no token-ID alignment.
"""
from collections import Counter
import math
import torch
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
def candidate_kd(edges,student,teacher):
    groups={}
    for i,e in enumerate(edges):groups.setdefault((e['t'],e['p']),[]).append(i)
    terms=[]
    for ix in groups.values():
        t=student.new_tensor([teacher.score(edges[i]['p'],edges[i]['w']) for i in ix]).softmax(0)
        terms.append(torch.nn.functional.kl_div(student[ix].log_softmax(0),t,reduction='sum'))
    return torch.stack(terms).mean()
def path_rl(edges,scores,gold,teacher=None,group=8):
    """On-policy score-function loss over locally normalized paths; detached rewards."""
    if group<2 or group>32:raise ValueError('rollout group')
    states={}
    for i,e in enumerate(edges):states.setdefault((e['t'],e['p']),[]).append(i)
    logs=[];rewards=[]
    for _ in range(group):
        p='';l=scores.new_zeros(());r=0.;teacher_r=0.
        for t,w in enumerate(gold):
            ix=states[t,p];z=scores[ix].log_softmax(0);j=int(torch.multinomial(z.detach().exp(),1));e=edges[ix[j]]
            l=l+z[j];r+=e['w']==w
            if teacher is not None:
                q=scores.new_tensor([teacher.score(edges[k]['p'],edges[k]['w']) for k in ix]).log_softmax(0)
                teacher_r+=float(q[j]-z[j].detach())
            p=e['w']
        logs.append(l);rewards.append(r/len(gold)+.1*teacher_r/len(gold))
    r=scores.new_tensor(rewards);adv=(r-r.mean())/r.std(unbiased=False).clamp_min(1e-8)
    return -(torch.stack(logs)*adv.detach()).mean()
