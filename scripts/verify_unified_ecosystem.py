"""Verify shared architecture contract against the existing frozen TinyKk core.
No network, no model loading, no changes to checkpoints.
"""
import json
import sys
from pathlib import Path
from itertools import product

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tinykk.core_contract import verify_core

def require(ok, message):
    if not ok:
        raise ValueError(message)

def verify(manifest):
    require(manifest["schema"] == "cvnss.ecosystem/1", "ecosystem schema")
    core = verify_core()
    abi = core["feature_abi"]
    expected = manifest["linguistic"]
    for key in ("schema", "sizes", "rules_sha256", "inventory_sha256",
                "converter_sha256", "surface_policy"):
        require(abi[key] == expected[key], "feature ABI drift: " + key)
    for key in ("fields", "mapping_sha256", "formal_surface_count", "reserved", "zero_onset_id"):
        require(core[key] == expected[key], "core drift: " + key)
    roles = {"CVNSS4.0":"linguistic-dna", "B27":"base27-codec",
             "trit-engine":"ternary-compute", "TinyKk":"structured-intelligence",
             "vinano":"generative-model-factory", "kifa":"probabilistic-inference",
             "Vcorplus":"data-foundation", "kokakola":"compiler-native-execution"}
    require({k:v["role"] for k,v in manifest["roles"].items()} == roles, "role registry drift")
    require(manifest["math"]["trits"] == [-1,0,1], "trit order")
    require(manifest["math"]["digit_range"] == [0,26], "digit domain")
    require(manifest["math"]["digit_formula"] == "9*(t0+1)+3*(t1+1)+(t2+1)", "digit formula")
    require(manifest["math"]["crt108"] == {"moduli":[4,27],"inverse":"(81*a+28*b)%108"}, "CRT contract")
    for d, (a,b,c) in enumerate(product((-1,0,1), repeat=3)):
        require(d == 9*(a+1)+3*(b+1)+(c+1), "digit mapping")
        require((a,b,c) == (d//9-1, (d//3)%3-1, d%3-1), "digit inverse")
    for n in range(108):
        require((81*(n%4)+28*(n%27))%108 == n, "CRT inverse")
    words = manifest["corpus"]["words"]
    require(words == {"train":19196879,"validation":399152,"test":403969}, "corpus split contract")
    require(sum(words.values()) == 20000000, "corpus total")
    return {"status":"pass", "scope":"local manifest, frozen mapping and abstract math only",
            "roles":len(roles), "formal_surfaces":core["formal_surface_count"],
            "digit_vectors":27, "crt_vectors":108}

if __name__ == "__main__":
    path = ROOT / "specs" / "unified-ecosystem.v1.json"
    print(json.dumps(verify(json.loads(path.read_text(encoding="utf-8"))), ensure_ascii=False))
