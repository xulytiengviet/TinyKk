"""Verify every Vcorplus shard without loading the corpus into RAM."""
import argparse, gzip, hashlib, json
from collections import Counter
from pathlib import Path
def sha_file(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    root=a.root.resolve();m=json.loads((root/'manifest.json').read_bytes())
    groups={};ids=set();records=Counter();words=Counter();sources=Counter();shards=0
    for e in m['files']:
        f=(root/e['path']).resolve();split=e['path'].split('/')[0]
        if not f.is_relative_to(root) or split not in ('train','validation','test') or sha_file(f)!=e['sha256']:raise ValueError('shard integrity')
        h=hashlib.sha256();nr=nw=0
        with gzip.open(f,'rb') as stream:
            for line in stream:
                if len(line)>4_000_000:raise ValueError('record limit')
                h.update(line);r=json.loads(line);text=r['text'];rid=r['id']
                if r['split']!=split or hashlib.sha256(text.encode()).hexdigest()!=rid or not all(r.get(k) for k in ('source','doc_id','url','license')) or r.get('attribution') is None:raise ValueError('provenance')
                group=(r['source'],r['doc_id'])
                if group in groups and groups[group]!=split:raise ValueError('group leakage')
                groups[group]=split
                if rid in ids:raise ValueError('duplicate raw record')
                ids.add(rid);nr+=1;nw+=r['words'];sources[r['source']]+=r['words']
        if nr!=e['rows'] or nw!=e['words'] or h.hexdigest()!=e['jsonl_sha256']:raise ValueError('shard totals/hash')
        records[split]+=nr;words[split]+=nw;shards+=1
    for s,stats in m['by_split'].items():
        if records[s]!=stats['records'] or words[s]!=stats['words']:raise ValueError('split totals')
    report={'schema':1,'shards_verified':shards,'records':dict(records),'words':dict(words),'source_words':dict(sources),'document_groups':len(groups),'raw_duplicate_records':0,'cross_split_groups':0,'manifest_sha256':sha_file(root/'manifest.json'),'scope':'integrity and raw/group split; not semantic or license adjudication'}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(report,indent=2));print(json.dumps(report))
if __name__=='__main__':main()
