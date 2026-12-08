"""TinyKk: actual Student Transformer training; bounded research harness."""
import argparse, hashlib, json, math, random, sys, time
from pathlib import Path
import torch
from torch import nn
from torch.nn import functional as F
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'vendor'/'Student'))
from train import Student, T, V, export
from infer import load_packed
from lattice_rl import lattice_step

def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,obj): Path(p).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def batch(rows,device):
    x=nn.utils.rnn.pad_sequence([torch.tensor(r['ids'][:-1]) for r in rows],batch_first=True,padding_value=285).to(device)
    y=nn.utils.rnn.pad_sequence([torch.tensor(r['ids'][1:]) for r in rows],batch_first=True,padding_value=285).to(device)
    mask=nn.utils.rnn.pad_sequence([torch.tensor(r['mask'][1:],dtype=torch.bool) for r in rows],batch_first=True,padding_value=False).to(device)
    return x,y.masked_fill(~mask,-100)
def loss(m,rows,device):
    x,y=batch(rows,device)
    ce=F.cross_entropy(m(x).transpose(1,2),y,ignore_index=-100,reduction='none')
    return (ce.sum(1)/(y!=-100).sum(1).clamp_min(1)).mean()
def token_loss(m,rows,device):
    x,y=batch(rows,device)
    return F.cross_entropy(m(x).transpose(1,2),y,ignore_index=-100)
CHOICES=[ord(c)+27 for c in 'ABC']
def action_logp(m,row,device):
    x=torch.tensor([row['prefix']],device=device)
    return m(x)[0,-1,CHOICES].log_softmax(-1)
@torch.no_grad()
def evaluate(m,rows,device):
    m.eval();out={}
    for lang in ('vi','en','multi'):
        subset=[r for r in rows if r['kind']=='cpt' and r['lang']==lang]
        n=bytes_=0;total=0.
        for i in range(0,len(subset),8):
            part=subset[i:i+8];x,y=batch(part,device)
            total+=float(F.cross_entropy(m(x).transpose(1,2),y,ignore_index=-100,reduction='sum'))
            n+=int((y!=-100).sum());bytes_+=sum(r['bytes'] for r in part)
        if n:out[lang]={'nll':total/n,'ppl':math.exp(min(700,total/n)),'bits_per_byte':total/(math.log(2)*bytes_),'tokens':n}
    qs=[r for r in rows if r['kind']=='choice']
    if qs:out['choice']={'n':len(qs),'accuracy':sum(int(action_logp(m,r,device).argmax())=='ABC'.index(r['answer']) for r in qs)/len(qs)}
    m.train();return out
def norm(a):
    sd=a.std(unbiased=False);return (a-a.mean())/sd if sd>1e-8 else torch.zeros_like(a)
def update(opt,m,obj):
    if not torch.isfinite(obj):raise RuntimeError('non-finite loss')
    opt.zero_grad();obj.backward();nn.utils.clip_grad_norm_(m.parameters(),1.0,error_if_nonfinite=True);opt.step()
def rl_step(m,rows,opt,device,teacher=None):
    # Explicit constrained policy, not unconstrained autoregressive rollout.
    group=8 if teacher is None else 4
    with torch.no_grad():
        old=torch.stack([action_logp(m,r,device) for r in rows])
        acts=torch.multinomial(old.exp(),group,replacement=True)
        correct=torch.tensor(['ABC'.index(r['answer']) for r in rows],device=device)[:,None]
        reward=(acts==correct).float()
        centered=reward-reward.mean(1,keepdim=True)
        advantage=norm(centered.flatten()).reshape_as(centered) if teacher is None else torch.stack([norm(r) for r in reward])
        old_selected=old.gather(1,acts)
        if teacher is not None:
            t=torch.stack([action_logp(teacher,r,device) for r in rows]).gather(1,acts)
            advantage=(.8*advantage+t-old_selected).clamp(-20,20)
    for _ in range(2):
        logp=torch.stack([action_logp(m,r,device) for r in rows]).gather(1,acts)
        ratio=(logp-old_selected).exp()
        obj=-torch.minimum(ratio*advantage,ratio.clamp(.8,1.28)*advantage).mean()
        update(opt,m,obj)
    return float(reward.mean())
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--data',default='runs/prepared/dataset.json');p.add_argument('--out',default='runs/tiny')
    p.add_argument('--steps',type=int,default=60);p.add_argument('--rl-steps',type=int,default=20);p.add_argument('--qat-steps',type=int,default=30)
    p.add_argument('--seed',type=int,default=27);p.add_argument('--batch',type=int,default=4);p.add_argument('--device',choices=['cpu','cuda'],default='cpu')
    p.add_argument('--lattice-train');p.add_argument('--lattice-steps',type=int,default=20)
    p.add_argument('--base-manifest');p.add_argument('--teacher-manifest');a=p.parse_args()
    if min(a.steps,a.rl_steps,a.qat_steps,a.batch)<=0:raise ValueError('positive steps and batch required')
    torch.manual_seed(a.seed);random.seed(a.seed);torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    device=a.device;start=time.time();out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    data=json.loads(Path(a.data).read_text(encoding='utf-8'));splits=data['data'];train=splits['train']
    fingerprint={'mode':data['mode'],'converter_sha256':data['converter_sha256'],'vocab':V,'context':T,'student_revision':json.loads((ROOT/'upstreams.lock.json').read_text())['commits']['Student']}
    m=Student().float().to(device)
    def load_manifest(path,model):
        path=Path(path);manifest=json.loads(path.read_text(encoding='utf-8'))
        if manifest['fingerprint']!=fingerprint:raise ValueError('checkpoint tokenizer/model mismatch')
        w=path.parent/manifest['checkpoint']
        if digest(w)!=manifest['sha256']:raise ValueError('checkpoint digest mismatch')
        model.load_state_dict(torch.load(w,map_location=device,weights_only=True),strict=True)
        model.trit(bool(manifest.get('ternary_ste',False)))
    if a.base_manifest:load_manifest(a.base_manifest,m)
    m.trit(False)
    teacher=None
    if a.teacher_manifest:
        teacher=Student().float().to(device);load_manifest(a.teacher_manifest,teacher);teacher.eval()
        for param in teacher.parameters():param.requires_grad_(False)
    report={'schema':1,'seed':a.seed,'device':device,'parameters':sum(p.numel() for p in m.parameters()),'fingerprint':fingerprint,'input_sha256':data['input_sha256'],'base':'supplied' if a.base_manifest else 'random initialization (not pretrained)','stages':[]}
    def save(stage,**extra):
        path=out/(stage+'.pt');torch.save({k:v.detach().cpu() for k,v in m.state_dict().items()},path)
        meta={'stage':stage,'checkpoint':path.name,'sha256':digest(path),'fingerprint':fingerprint,'dev':evaluate(m,splits['dev'],device),**extra}
        write(out/(stage+'.json'),meta);report['stages'].append(meta);print(stage,meta['dev'],flush=True)
    vi=[r for r in train if r['kind']=='cpt' and r['lang']=='vi']
    replay=[r for r in train if r['kind']=='cpt' and r['lang']!='vi']
    short=[r for r in train if r['kind'] in ('sft','choice') and len(r['ids'])<=129]
    long=[r for r in train if r['kind']=='long' and 129<len(r['ids'])<=T+1]
    choices=[r for r in train if r['kind']=='choice']
    # Tiny curriculum uses 128/256; accept shorter documents only as smoke fixtures.
    if not long:long=[r for r in train if r['kind']=='long']
    if not all((vi,replay,short,long,choices)):raise ValueError('missing required training strata')
    sample=lambda pool:random.choices(pool,k=a.batch)
    save('base')
    opt=torch.optim.AdamW(m.parameters(),lr=3e-4)
    for _ in range(a.steps):update(opt,m,.6*token_loss(m,sample(vi),device)+.4*token_loss(m,sample(replay),device))
    save('cpt',mixture='0.6/0.4 token-normalized objective per stratum')
    opt=torch.optim.AdamW(m.parameters(),lr=2e-4)
    for _ in range(a.steps):update(opt,m,loss(m,sample(short),device))
    save('sft-short')
    for i in range(a.steps):update(opt,m,loss(m,sample(long if i%20<3 else short),device))
    save('sft-long',long_steps=sum(i%20<3 for i in range(a.steps)),max_input=T)
    opt=torch.optim.AdamW(m.parameters(),lr=5e-5)
    rewards=[rl_step(m,sample(choices),opt,device) for _ in range(a.rl_steps)]
    save('rlvr',mean_train_rollout_reward=sum(rewards)/len(rewards),policy='restricted A/B/C')
    if a.lattice_train:
        rows=json.loads(Path(a.lattice_train).read_text(encoding='utf-8'))
        if not rows or a.lattice_steps<1:raise ValueError('nonempty lattice training data required')
        lattice_rewards=[lattice_step(m,random.choice(rows),opt,device) for _ in range(a.lattice_steps)]
        save('lattice-rlvr',mean_train_path_reward=sum(lattice_rewards)/len(lattice_rewards),examples=len(rows),group=8)
    if teacher is not None:
        rewards=[rl_step(m,sample(choices),opt,device,teacher) for _ in range(a.rl_steps)]
        save('opd',mean_train_rollout_reward=sum(rewards)/len(rewards),policy='same-ABI teacher, restricted A/B/C')
    else:report['opd']='skipped: compatible teacher not provided'
    m.trit(True);opt=torch.optim.AdamW(m.parameters(),lr=1e-4)
    for i in range(a.qat_steps):
        obj=.6*token_loss(m,sample(vi),device)+.4*token_loss(m,sample(replay),device) if i%2==0 else loss(m,sample(short),device)
        update(opt,m,obj)
    save('qat',ternary_ste=True)
    report['test_final']=evaluate(m,splits['test'],device)
    report['trit_payload_bytes']=export(m,out);report['seconds']=time.time()-start
    packed=load_packed(out).to(device);m.eval()
    with torch.no_grad():
        x,_=batch(splits['dev'][:1],device)
        err=float((m(x)-packed(x)).abs().max())
    report['packed_logit_max_abs_error']=err
    if err>1e-3:raise RuntimeError('packed inference parity failure')
    write(out/'report.json',report);print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
