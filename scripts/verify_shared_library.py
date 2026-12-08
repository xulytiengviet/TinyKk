"""Validate curated shared registry, not remote implementation compatibility."""
import argparse
import hashlib
import json
from pathlib import Path
from verify_unified_ecosystem import verify

ROOT = Path(__file__).resolve().parents[1]
LAYERS = {"foundation", "linguistic", "data", "model", "inference", "speech",
          "compiler", "edge", "signal", "trust", "application"}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--converter", type=Path)
    args = p.parse_args()
    cat = json.loads((ROOT / "specs/shared-library.v1.json").read_text(encoding="utf-8"))
    contract = json.loads((ROOT / "specs/unified-ecosystem.v1.json").read_text(encoding="utf-8"))
    require(cat["schema"] == "cvnss.shared-library/1", "schema")
    require(cat["contract"] == "specs/unified-ecosystem.v1.json", "contract path")
    require(cat["converter"]["sha256"] == contract["linguistic"]["converter_sha256"], "converter mismatch")
    names = set()
    for row in cat["projects"]:
        name = row["repo"]
        require(name.lower() not in names, "duplicate: " + name)
        names.add(name.lower())
        require(row["layer"] in LAYERS, "layer: " + name)
        require(row["url"] == "https://github.com/xulytiengviet/" + name, "repository URL: " + name)
        require(all(isinstance(row[k], str) and row[k].strip() for k in
                    ("field", "bridge", "status", "evidence")), "metadata: " + name)
        require(row["evidence"] in {"README inspected", "repository listed; integration proposed"}, "evidence")
    require(set(k.lower() for k in contract["roles"]) <= names, "missing foundational project")
    require({"tinytrit", "bilascript", "vllm-esp32-s3", "bila-g2p", "nhdl",
             "biotrit", "b27-pqc-128", "cirhub", "com"} <= names, "missing required companion")
    converter_checked = False
    if args.converter:
        require(hashlib.sha256(args.converter.read_bytes()).hexdigest() == cat["converter"]["sha256"],
                "local converter SHA-256 mismatch")
        converter_checked = True
    core = verify(contract)
    print(json.dumps({"status":"pass", "scope":"local registry, frozen feature mapping and abstract math only",
                      "projects":len(names), "converter_bytes_checked":converter_checked, "core":core}))

if __name__ == "__main__":
    main()
