"""Four-component CVNSS structured embedding and exact first-order lattice CRF."""
import torch
from torch import nn
from .linguistic import SIZES,features,analyze,feature_abi
SEMANTIC_RANK=4
def ranker_abi(d=32):
    return {**feature_abi(),'semantic_rank':SEMANTIC_RANK,'architecture':'four-component-v2-pair-interaction','embedding_dim':d}
RANKER_ABI=ranker_abi() # compatibility snapshot only
class StructuredEmbedding(nn.Module):
    """Onset + untoned rime + tone + learned surface residual.

    Semantic residual is not a preassigned meaning: it is learned from corpus.
    Known rows have exact IDs; OOV uses order-sensitive UTF-8 pooling without hashing.
    """
    def __init__(self,d=32):
        super().__init__()
        if not isinstance(d,int) or not 4<=d<=1024:raise ValueError('embedding dimension')
        self.d=d
        self.onset=nn.Embedding(SIZES[0],d,padding_idx=0)
        self.rime=nn.Embedding(SIZES[1],d,padding_idx=0)
        self.tone=nn.Embedding(SIZES[2],d,padding_idx=0)
        self.surface=nn.Embedding(SIZES[3],SEMANTIC_RANK,padding_idx=0)
        self.byte=nn.Embedding(256,SEMANTIC_RANK)
        self.semantic_project=nn.Linear(SEMANTIC_RANK,d,bias=False)
    def components(self,words):
        if not words:
            z=self.onset.weight.new_empty((0,self.d));return z,z,z,z
        ids=torch.tensor([features(w) for w in words],device=self.onset.weight.device,dtype=torch.long)
        s=self.surface(ids[:,3]);fallback=[]
        for w,i in zip(words,ids[:,3].tolist()):
            if i!=0:
                fallback.append(s.new_zeros(SEMANTIC_RANK));continue
            b=torch.tensor(list(w.encode('utf8')),device=s.device,dtype=torch.long)
            if not b.numel():fallback.append(s.new_zeros(SEMANTIC_RANK));continue
            z=self.byte(b);pos=torch.linspace(-1,1,b.numel(),device=s.device,dtype=s.dtype)
            # Different position moments per channel; bounded pooling uses all bytes.
            p=torch.stack((torch.ones_like(pos),pos,pos.square(),pos.pow(3)),dim=-1)
            fallback.append((z*p).mean(0))
        return self.onset(ids[:,0]),self.rime(ids[:,1]),self.tone(ids[:,2]),self.semantic_project(s+torch.stack(fallback))
    def forward(self,words):
        a,b,c,d=self.components(words);return (a+b+c+d)*.5
class Ranker(nn.Module):
    def __init__(self,d=32):
        super().__init__();self.emb=StructuredEmbedding(d)
        # Old linear concatenation was additive in p and w, incapable of true pair interaction.
        self.head=nn.Sequential(nn.Linear(4*d,d),nn.Tanh(),nn.Linear(d,1))
    def forward(self,edges):
        if not edges:return self.emb.onset.weight.new_empty((0,))
        words=list(dict.fromkeys([e[k] for e in edges for k in ('p','w')]))
        index={w:i for i,w in enumerate(words)};z=self.emb(words)
        p=z[[index[e['p']] for e in edges]];w=z[[index[e['w']] for e in edges]]
        return self.head(torch.cat((p,w,p*w,(p-w).abs()),-1)).squeeze(-1)

def partition(edges,scores):
    if not edges or len(edges)!=len(scores):raise ValueError('empty/mismatched graph')
    layer={'':scores.new_zeros(())};n=max(e['t'] for e in edges)+1
    for t in range(n):
        nxt={}
        for i,e in enumerate(edges):
            if e['t']==t and e['p'] in layer:nxt.setdefault(e['w'],[]).append(layer[e['p']]+scores[i])
        if not nxt:raise ValueError('disconnected graph')
        layer={w:torch.logsumexp(torch.stack(a),0) for w,a in nxt.items()}
    return torch.logsumexp(torch.stack(list(layer.values())),0)
def crf_loss(edges,scores,gold):
    if len(gold)!=max(e['t'] for e in edges)+1:raise ValueError('gold length')
    ix=[];p=''
    for t,w in enumerate(gold):
        a=[i for i,e in enumerate(edges) if (e['t'],e['p'],e['w'])==(t,p,w)]
        if len(a)!=1:raise ValueError('gold path missing or duplicate edge')
        ix+=a;p=w
    return partition(edges,scores)-scores[ix].sum()
def viterbi(edges,scores):
    layer={'':(0.,[])}
    for t in range(max(e['t'] for e in edges)+1):
        nxt={}
        for i,e in enumerate(edges):
            if e['t']!=t or e['p'] not in layer:continue
            s,p=layer[e['p']];v=s+float(scores[i].detach());w=e['w']
            if w not in nxt or v>nxt[w][0]:nxt[w]=(v,p+[w])
        if not nxt:raise ValueError('disconnected graph')
        layer=nxt
    return max(layer.values(),key=lambda x:x[0])
