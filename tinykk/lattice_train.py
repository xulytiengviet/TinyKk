"""Train structured candidate scorer on silver paths; frozen real LM edge scores."""
import argparse,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from .model import TinyKk
from .structured import Ranker,crf_loss,viterbi,partition
from .distill import ByteTeacher,candidate_kd,path_rl
def neural(m,edges):
    xs=[];ys=[]
    for e in edges:
        a=e['ids'];k=e['offset'];xs.append(torch.tensor(a[:-1]));ys.append(torch.tensor([-100]*(k-1)+a[k:]))
    x=torch.nn.utils.rnn.pad_sequence(xs,batch_first=True,padding_value=285)
    y=torch.nn.utils.rnn.pad_sequence(ys,batch_first=True,padding_value=-100)
    with torch.no_grad():
        ce=F.cross_entropy(m(x).transpose(1,2),y,reduction='none',ignore_index=-100)
        return -ce.sum(1)/(y!=-100).sum(1)
def main():
    p=argparse.ArgumentParser();p.add_argument('--silver',type=Path,required=True);p.add_argument('--checkpoint',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--steps',type=int,default=100);p.add_argument('--seed',type=int,default=27);a=p.parse_args()
    if not 1<=a.steps<=100000:raise ValueError('steps')
    torch.set_num_threads(2);torch.manual_seed(a.seed);rng=random.Random(a.seed)
    cp=torch.load(a.checkpoint,map_location='cpu',weights_only=True);fp=cp['fingerprint'];m=TinyKk(fp['profile'],64);m.load_state_dict(cp['model'],strict=True);m.quantize(fp['qat'],fp['qat']);m.eval()
    src=json.loads(a.silver.read_text());data=src['data']
    if not all(data.values()):raise ValueError('empty silver strata')
    train=data['train'];teacher=ByteTeacher(' '.join(r['gold']) for r in train);ranker=Ranker();opt=torch.optim.AdamW(ranker.parameters(),lr=.002)
    # Cache only bounded pilot examples; freeze LM.
    cache={s:[neural(m,r['edges']) for r in rows] for s,rows in data.items()}
    def evaluate():
        report={}
        with torch.no_grad():
            for split in ('validation','test'):
                rows=data[split];base=hybrid=0;amb_correct=amb_n=0
                for r,z in zip(rows,cache[split]):
                    es=r['edges'];gold=r['gold'];b=viterbi(es,z)[1];h=viterbi(es,z+ranker(es))[1]
                    base+=b==gold;hybrid+=h==gold
                    for i,w in enumerate(gold):
                        if len({e['w'] for e in es if e['t']==i})>1:amb_n+=1;amb_correct+=h[i]==w
                n=src['stats'][split]['attempted']
                report[split]={'attempted':n,'covered':len(rows),'base_exact':base,'hybrid_exact':hybrid,'end_to_end_hybrid':hybrid/n if n else None,'conditional_hybrid':hybrid/len(rows),'ambiguous_slot_accuracy':amb_correct/amb_n if amb_n else None}
        return report
    before=evaluate()
    for i in range(a.steps):
        j=rng.randrange(len(train));r=train[j];es=r['edges'];z=cache['train'][j]+ranker(es)
        obj=crf_loss(es,z,r['gold'])+.1*candidate_kd(es,z,teacher)+.05*path_rl(es,z,r['gold'],teacher)
        if not torch.isfinite(obj):raise RuntimeError('nonfinite lattice loss')
        opt.zero_grad();obj.backward();torch.nn.utils.clip_grad_norm_(ranker.parameters(),1,error_if_nonfinite=True);opt.step()
    after=evaluate();a.out.mkdir(parents=True,exist_ok=False)
    torch.save(ranker.state_dict(),a.out/'ranker.pt')
    report={'schema':1,'source':'silver source recovery, no external teacher','train':len(train),'steps':a.steps,'stats':src['stats'],'before':before,'after':after}
    (a.out/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
if __name__=='__main__':main()
