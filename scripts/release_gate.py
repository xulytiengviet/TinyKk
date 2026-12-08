"""Fail closed: engineering tests are not evidence of final research release."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);a=p.parse_args()
required=('full_corpus_integrity','full_train_nano','full_train_edge50','coverage_independent','quality_ablation','kk_native_ffi','native_target_memory','security_review','formal_refinement')
obj=json.loads(a.evidence.read_text());missing=[]
for k in required:
    e=obj.get(k)
    if not isinstance(e,dict) or e.get('status')!='pass' or not isinstance(e.get('evidence'),str) or not e['evidence'].strip():missing.append(k)
print(json.dumps({'release':'blocked' if missing else 'ready for human evidence review','missing':missing,'note':'Evidence references require independent review; this script is not a certification.'},indent=2))
raise SystemExit(bool(missing))
