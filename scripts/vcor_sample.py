"""Read a bounded, verified Vcorplus sample using its original streaming reader."""
import argparse, hashlib, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'vendor'/'Vcorplus'/'corpus20'))
from read import rows
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT/'vendor'/'Vcorplus'/'data'/'v1');p.add_argument('--out',type=Path,required=True)
p.add_argument('--train',type=int,default=256);p.add_argument('--eval',type=int,default=64);a=p.parse_args()
if min(a.train,a.eval)<1:raise ValueError('positive limits required')
manifest_path=a.root/'manifest.json';manifest=json.loads(manifest_path.read_bytes())
# Verify compressed shards before reading. Limit reading to the first shard per split for this pilot.
chosen=[]
for split in ('train','validation','test'):
    entries=[x for x in manifest['files'] if x['path'].split('/')[0]==split]
    if not entries:raise ValueError('missing split')
    e=entries[0];f=(a.root/e['path']).resolve()
    if not f.is_relative_to(a.root.resolve()):raise ValueError('unsafe path')
    if hashlib.sha256(f.read_bytes()).hexdigest()!=e['sha256']:raise ValueError('shard hash mismatch')
    chosen.append(e)
a.out.parent.mkdir(parents=True,exist_ok=True)
# Upstream rows() reads sequentially; verify each selected shard and never cross its declared row count.
counts={}
with a.out.open('x',encoding='utf-8') as out:
    for e,split in zip(chosen,('train','validation','test')):
        limit=min(a.train if split=='train' else a.eval,e['rows'])
        import itertools
        counts[split]=0
        for r in itertools.islice(rows(a.root,split),limit):
            if r['split']!=split or hashlib.sha256(r['text'].encode()).hexdigest()!=r['id']:raise ValueError('row provenance mismatch')
            out.write(json.dumps(r,ensure_ascii=False)+'\n');counts[split]+=1
print(json.dumps({'counts':counts,'manifest_sha256':hashlib.sha256(manifest_path.read_bytes()).hexdigest(),'shards':chosen},ensure_ascii=False))
