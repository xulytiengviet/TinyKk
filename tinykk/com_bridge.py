"""LLS bridge; import the pinned Cơm SDK explicitly, retain standalone ABI."""
import json,subprocess,sys,os
from pathlib import Path
from .core_contract import verify_core
ROOT=Path(__file__).resolve().parents[1]
def verify():
    from com.interop import verify_core as verify_shared
    a,b=verify_core(),verify_shared()
    if a!=b:raise ValueError("Cơm/TinyKk linguistic ABI drift")
    return a
def encode(text):
    from com.interop import encode as shared
    verify();return shared(text)
def score(source,prompt,previous,candidates,checkpoint,ranker):
    """Score one finite restoration slot with existing TinyKk scorer.
    Caller must obtain source from verified TRAIN export and candidates from
    an audited candidate graph. No generated answer is certified GOLD.
    """
    from com.interop import teacher_record,file_sha
    verify()
    checkpoint,ranker=Path(checkpoint).resolve(),Path(ranker).resolve()
    if not isinstance(previous,str) or len(previous)>8192:raise ValueError("context")
    # Validate schema before any native or model execution.
    ch,rh=file_sha(checkpoint),file_sha(ranker)
    teacher_record(source,prompt,candidates,[0]*len(candidates),ch,rh)
    def ids(s):
        p=subprocess.run(["node",str(ROOT/"scripts/codec.cjs"),"cvnss","encode",s],cwd=ROOT,check=True,capture_output=True,text=True,encoding="utf8",timeout=30)
        x=json.loads(p.stdout)
        if x[0]!=283 or x[-1]!=284:raise ValueError("codec boundary")
        return x
    prefix=ids(previous+" " if previous else "")[:-1]
    edges=[]
    for w in candidates:
        suffix=ids(w)[1:-1]
        if not suffix or len(prefix)+len(suffix)>65:raise ValueError("teacher context budget")
        edges.append(dict(t=0,p=previous,w=w,ids=prefix+suffix,offset=len(prefix)))
    p=subprocess.run([sys.executable,"-m","tinykk.lattice_score","--checkpoint",str(checkpoint),"--ranker",str(ranker)],cwd=ROOT,input=json.dumps(edges,ensure_ascii=False),check=True,capture_output=True,text=True,encoding="utf8",timeout=180)
    if (file_sha(checkpoint),file_sha(ranker))!=(ch,rh):raise ValueError("checkpoint changed during scoring")
    return teacher_record(source,prompt,candidates,json.loads(p.stdout),ch,rh)
