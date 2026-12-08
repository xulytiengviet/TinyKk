"""Structured Vietnamese spelling features and exact lattice CRF.
Features are orthographic, not a validated dialect-aware phoneme inventory.
"""
import hashlib,unicodedata
import torch
from torch import nn
TONES={'\u0300':1,'\u0301':2,'\u0309':3,'\u0303':4,'\u0323':5}
ONSETS=('ngh','ch','gh','gi','kh','ng','nh','ph','qu','th','tr','b','c','d','đ','g','h','k','l','m','n','p','r','s','t','v','x')
def bucket(s,n):return int.from_bytes(hashlib.sha256(s.encode()).digest()[:4],'little')%n
def features(word):
    chars=unicodedata.normalize('NFD',word.lower());tone=next((TONES[c] for c in chars if c in TONES),0)
    clean=unicodedata.normalize('NFC',''.join(c for c in chars if c not in TONES));on=next((x for x in ONSETS if clean.startswith(x)),'')
    return [ONSETS.index(on)+1 if on else 0,bucket(clean[len(on):],1024),tone,bucket(word.lower(),4096)]
class StructuredEmbedding(nn.Module):
    def __init__(self,d=32):
        super().__init__();self.tables=nn.ModuleList(nn.Embedding(n,d) for n in (len(ONSETS)+1,1024,6,4096))
    def forward(self,words):
        ids=torch.tensor([features(w) for w in words],device=self.tables[0].weight.device)
        return sum(t(ids[:,i]) for i,t in enumerate(self.tables))
class Ranker(nn.Module):
    def __init__(self,d=32):
        super().__init__();self.emb=StructuredEmbedding(d);self.head=nn.Linear(2*d,1)
    def forward(self,edges):
        p=self.emb([e['p'] for e in edges]);w=self.emb([e['w'] for e in edges]);return self.head(torch.cat([p,w],-1)).squeeze(-1)
