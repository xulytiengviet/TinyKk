"""Compact tied decoder with RoPE, GQA, SwiGLU and optional ternary STE."""
import math
import torch
from torch import nn
from torch.nn import functional as F
# d, layers, q_heads, kv_heads, ff; same 286-token ABI as Student, new checkpoint ABI.
PROFILES={"nano":(96,4,4,2,224),"micro":(192,6,6,2,640),"mini":(320,8,8,2,1024),"tiny":(448,12,8,2,1472),"edge50":(512,12,8,2,2240)}
class Linear(nn.Linear):
    ternary=False
    activation_int8=False
    def forward(self,x):
        w=self.weight
        if self.ternary:
            s=w.detach().abs().mean().clamp_min(1e-8)
            q=(w/s).round().clamp(-1,1)*s
            w=w+(q-w).detach()
        if self.activation_int8:
            s=x.detach().abs().amax(dim=-1,keepdim=True).clamp_min(1e-8)/127
            q=(x/s).round().clamp(-127,127)*s
            x=x+(q-x).detach()
        return F.linear(x,w)
def rope(x):
    n=x.shape[-2];d=x.shape[-1]
    f=torch.arange(0,d,2,device=x.device,dtype=torch.float32)
    a=torch.arange(n,device=x.device,dtype=torch.float32)[:,None]*torch.exp(-math.log(10000)*f/d)
    c,s=a.cos().to(x.dtype),a.sin().to(x.dtype)
    even,odd=x[...,::2],x[...,1::2]
    return torch.stack((even*c-odd*s,even*s+odd*c),dim=-1).flatten(-2)
class Block(nn.Module):
    def __init__(self,d,h,k,f):
        super().__init__();self.h=h;self.k=k;self.hd=d//h
        self.n1=nn.RMSNorm(d);self.n2=nn.RMSNorm(d)
        self.q=Linear(d,d,bias=False);self.kv=Linear(d,2*k*self.hd,bias=False);self.o=Linear(d,d,bias=False)
        self.g=Linear(d,f,bias=False);self.u=Linear(d,f,bias=False);self.down=Linear(f,d,bias=False)
    def forward(self,x):
        b,t,d=x.shape;z=self.n1(x)
        q=rope(self.q(z).view(b,t,self.h,self.hd).transpose(1,2))
        k,v=self.kv(z).view(b,t,2,self.k,self.hd).permute(2,0,3,1,4).unbind(0)
        k=rope(k).repeat_interleave(self.h//self.k,dim=1);v=v.repeat_interleave(self.h//self.k,dim=1)
        x=x+self.o(F.scaled_dot_product_attention(q,k,v,is_causal=True).transpose(1,2).reshape(b,t,d))
        z=self.n2(x);return x+self.down(F.silu(self.g(z))*self.u(z))
class TinyKk(nn.Module):
    def __init__(self,profile="nano",context=256):
        super().__init__()
        if profile not in PROFILES or not 16<=context<=1024:raise ValueError("profile/context")
        d,l,h,k,f=PROFILES[profile];self.profile=profile;self.context=context
        self.emb=nn.Embedding(286,d);self.blocks=nn.Sequential(*(Block(d,h,k,f) for _ in range(l)));self.norm=nn.RMSNorm(d)
        for m in self.modules():
            if isinstance(m,(nn.Linear,nn.Embedding)):nn.init.normal_(m.weight,std=.02)
    def forward(self,x):
        if x.ndim!=2 or not 1<=x.shape[1]<=self.context:raise ValueError("context")
        return F.linear(self.norm(self.blocks(self.emb(x))),self.emb.weight)
    def quantize(self,enabled=True,activation_int8=False):
        for m in self.modules():
            if isinstance(m,Linear):m.ternary=enabled;m.activation_int8=activation_int8
    @property
    def parameter_count(self):return sum(p.numel() for p in self.parameters())
