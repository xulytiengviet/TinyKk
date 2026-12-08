import argparse,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
lock=json.loads((ROOT/'upstreams.lock.json').read_text())
p=argparse.ArgumentParser();p.add_argument('--all',action='store_true');p.add_argument('--only',nargs='+',choices=list(lock['commits']));a=p.parse_args()
names=a.only if a.only else list(lock['commits']) if a.all else ['Student','kifa','B27','TriNet','VAI','kokakola','trit-engine']
def git(*args):return subprocess.check_output(['git',*map(str,args)],text=True).strip()
for name in names:
    d=ROOT/'vendor'/name;sha=lock['commits'][name]
    if not d.exists():
        d.mkdir(parents=True);git('-C',d,'init');git('-C',d,'remote','add','origin',f"https://github.com/{lock['owner']}/{name}.git")
        git('-C',d,'fetch','--depth=1','origin',sha);git('-C',d,'checkout','--detach',sha)
    if git('-C',d,'rev-parse','HEAD')!=sha or git('-C',d,'status','--porcelain','--untracked-files=no'):
        raise SystemExit(f'{name}: unexpected revision or dirty tree; review manually')
    print(name,sha)
