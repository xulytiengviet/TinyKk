# TinyKk — Vietnamese Native Ternary Intelligence (v1.0.0-rc1)

**Long Ngo · MIT · Open Source** | [Project website source](index.html) | [License](LICENSE)

Static Vietnamese terminal-style site: open `index.html` locally or configure GitHub Pages from `main` / root. See [website notes](site/README.md). Original TinyKk source is MIT; third-party libraries, frozen source-derived rule tables, datasets and checkpoints retain their applicable rights and terms.

Independent research framework inspired by Viettel AI & NVIDIA VAI-1.3 ([paper](https://arxiv.org/abs/2612.05507v1)), not affiliated with the authors. Goal: small high-quality Vietnamese language models via CVNSS4.0, Base27, ternary weights, KiFa and KokaKola.

## Quick start
Python 3.12, Git, Node 22, PyTorch CPU or CUDA. Run from repository root:

```sh
python scripts/bootstrap.py
python -m pip install -r requirements.txt
node scripts/ecosystem.mjs
node scripts/prepare.cjs data/smoke.jsonl runs/unicode unicode
python train_tiny.py --data runs/unicode/dataset.json --out runs/B0 --steps 60
```

For the CVNSS branch, keep the supplied private converter outside Git (copy to private/converter.cjs or set CVNSS_CONVERTER to its absolute path). Exact SHA-256 is pinned; no converter distribution.

```sh
node scripts/prepare.cjs data/smoke.jsonl runs/cvnss cvnss
python train_tiny.py --data runs/cvnss/dataset.json --out runs/B1 --steps 60
```

Each run writes actual tensor checkpoints, dev metrics, final test metrics, trit5 NPZ and packed-model parity. Use a new output directory each run. To use existing Student-compatible base or teacher, supply --base-manifest or --teacher-manifest pointing to a matching TinyKk checkpoint JSON. Teacher is optional, not automatically stronger. OPD is skipped without it. For inference with the upstream engine: `python vendor/Student/infer.py --root runs/B1 --mode trit --ids "[283]" --count 32` (returns IDs, not verified text).

## KK language
Build pinned KokaKola according to vendor/kokakola/kk/README.md (Stack/GHC/Alex/native toolchain). From vendor/kokakola run `stack exec koka -- -e ../../kk/trit-contract.kk` (expected 4). Verify vocabulary with `node kk/check-vocabulary.cjs /absolute/path/to/converter.js`. The KK contract is not a native training backend; compiler build is not certified here.

## Scope
- [Pinned sources](upstreams.lock.json): Student, KiFa, B27, TriNet, VAI, KokaKola, Trit Engine, optional Vcorplus and Tokenizer (`python scripts/bootstrap.py --all`).
- [Architecture](docs/ARCHITECTURE.md) and [data schema](docs/DATA.md).
- Student neural network (286 IDs, 96 dims, 4 layers, 256 context), not the VAI toy categorical model.
- Smoke fixtures are not a trained high-quality Vietnamese LLM. TinyKk still needs licensed real CPT/SFT/RLVR data, independent tests, stronger teacher, real KK/native kernel integration, MTP and deployment work.
- B0/B1 output names above are run labels; each run contains dense and QAT checkpoints, enabling four-way ablation. Initial model is random unless supplied base.

Respect each upstream license and dataset rights. No model weights, converter, Vcorplus corpus or third-party data are redistributed by this initial integration.

## v0.2: CVNSS4.0 Neural Lattice Core

[Architecture, corpus pilot and commands](docs/VNT-CORE.md). KokaKola v0.2, Vcorplus verified sample, TriNet candidate graph, real Student neural edge scores and exact KiFa search. Scope: first-order lattice and bounded corpus pilot; no claim of full-context global optimality or general LLM quality.

## v1.0 release candidate engineering track

See [release gates](docs/RELEASE-GATES.md) and [ABI](specs/ABI.md). The new `tinykk` Python package is a separate experimental family (Nano–Edge50); original v0.2 training remains available. No production certification or full-training claim.

### Frozen CVNSS Structured Embedding ABI 2

[Normative contract and compatibility](docs/STRUCTURED-ABI.md). Four components, source-locked inventories, no hash buckets, exact semantic row identities in the formal domain, explicit literal fallback and pairwise scoring. Retrain the ranker for ABI 2; retain LM weights. Legacy ranker inference is explicit only.

### Immutable linguistic core

[Core Constitution](docs/CORE-CONSTITUTION.md) · [Companion library registry](specs/ecosystem.json). `python -m tinykk.core_contract --verify` verifies the frozen full feature mapping without Torch. Trainable weights and optional adapters evolve independently.

### ViNano companion

[ViNano SDK](https://github.com/xulytiengviet/vinano) · [Shared linguistic contract adapter](https://github.com/xulytiengviet/vinano/blob/ce7481915e415d1b84f96b0758c3377cbe3d9992/docs/TINYKK.md). Frozen structured ABI 2 is vendored unchanged on the ViNano side. Exchange exact CQN text and feature IDs; token, model and native ABIs are distinct. No automatic checkpoint migration or claim of shared benchmark certification. See website snapshot and ViNano Actions for current status.

## Unified CVNSS4.0 ecosystem — contract v1

CVNSS4.0 là DNA ngôn ngữ; Base27 và Trit là nền tảng toán học; TinyKk là lõi trí tuệ cấu trúc; ViNano là nhà máy huấn luyện và chưng cất mô hình sinh; KiFa là cơ chế suy luận; Vcorplus là nền tảng dữ liệu; KokaKola là hướng phát triển compiler và native execution.

**Vai trò của kho này:** Lõi trí tuệ cấu trúc / structured intelligence. Sở hữu feature ABI 2 đã đóng băng; huấn luyện ranker/embedding độc lập. Chạy `python scripts/verify_unified_ecosystem.py` để kiểm tra hợp đồng cục bộ.

[Hợp đồng máy đọc v1.0.0 (immutable revision)](https://github.com/xulytiengviet/TinyKk/blob/322d3dea0b97df5a0da448cdecf4a9a5ebca7b6c/specs/unified-ecosystem.v1.json) · [Registry hiện hành](https://github.com/xulytiengviet/TinyKk/blob/main/specs/unified-ecosystem.v1.json) · [Verifier](https://github.com/xulytiengviet/TinyKk/blob/main/scripts/verify_unified_ecosystem.py).

Trao đổi nguyên văn CQN/UTF-8 và feature IDs có fingerprint; token IDs, trọng số, model ABI, wire formats và native ABI vẫn độc lập. Các pin và giấy phép hiện hữu giữ nguyên. Hợp đồng kiến trúc không phải bằng chứng CI, huấn luyện, hiệu năng hay tương thích runtime hoàn chỉnh.

## Cơm federation extension v1
TinyKk is LLS (linguistic leader and teacher); [Cơm](https://github.com/xulytiengviet/com) is the shared data/feature distribution authority, with frozen ABI 2 inherited unchanged from TinyKk. [ViNano](https://github.com/xulytiengviet/ViNano) is the reference student architecture. This extends, rather than rewrites, the immutable unified ecosystem v1.0.0. See [integration](docs/COM-FEDERATION.md).

## Shared Technology Library v1.1.0

**Đóng băng cấu trúc ngôn ngữ, không đóng băng năng lực học của AI.**

[Danh mục 49 repository](docs/SHARED-LIBRARY.md) · [Machine-readable registry](specs/shared-library.v1.json) · [Verifier](scripts/verify_shared_library.py). This curated registry is not an automatic installer or runtime certification. Existing ABI and dependency pins are unchanged.

[ViCore](https://github.com/xulytiengviet/vicore) is the L4 integration SDK for the published five-layer architecture; frozen ABI remains owned by TinyKk. Its v0.1 SDK uses the immutable 49-project v1.1.0 registry snapshot; newer catalog revisions need an explicit pin update.
