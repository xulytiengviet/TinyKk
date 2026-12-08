"""One-command local CPU pipeline. Explicit bounded smoke or complete corpus epoch."""
import argparse,os,subprocess,sys,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--profile',choices=['nano','micro','mini','tiny','edge50'],default='nano');p.add_argument('--smoke',action='store_true');p.add_argument('--epochs',type=int,default=1);p.add_argument('--threads',type=int,default=2);a=p.parse_args()
out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
def run(*args):subprocess.run(list(map(str,args)),cwd=ROOT,check=True)
py=sys.executable
run(py,'scripts/bootstrap.py','--only','Student','kifa','B27','TriNet','Vcorplus')
run(py,'scripts/audit_corpus.py','vendor/Vcorplus/data/v1',out/'integrity.json')
run('node','--max-old-space-size=2048','scripts/full_data.mjs','vendor/Vcorplus/data/v1',out/'data','vendor/B27/cvnss.cjs','cvnss',128 if a.smoke else 0,64 if a.smoke else 256)
run(py,'-m','tinykk.train','--data',out/'data','--out',out/'model','--profile',a.profile,'--epochs',a.epochs,'--max-steps',2 if a.smoke else 0,'--batch',1,'--threads',a.threads)
run(py,'scripts/vcor_sample.py','--out',out/'silver-source.jsonl','--train',128 if a.smoke else 2048,'--eval',64 if a.smoke else 256)
run('node','scripts/silver.mjs',out/'silver-source.jsonl',out/'data'/'lexicon.json',out/'silver.json','vendor/B27/cvnss.cjs')
run(py,'-m','tinykk.lattice_train','--silver',out/'silver.json','--checkpoint',out/'model'/'resume.pt','--out',out/'lattice','--steps',100 if a.smoke else 1000)
cc=shutil.which(os.environ.get('CC','cc'))
if not cc:raise SystemExit('C compiler not available; native gate not completed')
lib=out/('tinykk.dll' if os.name=='nt' else 'libtinykk.so')
flags=['-shared'] if os.name=='nt' else ['-shared','-fPIC']
run(cc,'-std=c11','-O2',*flags,'native/trit.c','-o',lib)
run(py,'-m','tinykk.packed_model','--checkpoint',out/'model'/'resume.pt','--out',out/'packed','--lib',lib)
run('node','scripts/restore.mjs','vendor/B27/cvnss.cjs',out/'data'/'lexicon.json',out/'model'/'resume.pt',out/'lattice'/'ranker.pt','cvss','Lij hoal')
print('Pipeline completed; independent quality and final release gates are separate.')
