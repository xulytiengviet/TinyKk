# v1.0 release candidate — no audit bypass

v0.3 universal graph and explicit lossless envelope; optional phonetic dictionary (not built-in B27-G2P). v0.4 streaming full-corpus tool, verified split totals, mmap epoch sampler and resume, adaptive same-corpus replay; real multilingual forgetting not measured. v0.5 structured orthographic embeddings and exact CRF reference (separate ranking model, not integrated into LM trainer). v0.6 train-only byte-count teacher, candidate KL and on-policy path reward reference, no external checkpoint, not frontier cross-tokenizer OPD. v0.7 C scalar packed dot/matvec and INT8 activation wrapper, no end-to-end native Transformer or KK FFI yet. v0.8 model family and CPU trainer. v0.9 conformance tests, finite fuzz and native parity; independent benchmark/pentest/Lean proof not completed. v1.0rc1 ABI and Python SDK, not stable production release.

No manual GOLD required for training; original source is silver target. Independent held-out quality still requires representative evaluation and explicit limitations. Full corpus ingestion is not the same as training all epochs. All release gates are fail-closed: no promotion to v1.0 unless full train, independent evaluation, actual target hardware profiling, native KK integration, scoped security audit and formal proof/refinement have evidence. Teacher external not required; report statistical teacher as a substitute, not exact VAI OPD. Source licenses apply.

References: SozKZ Llama 50M https://huggingface.co/stukenov/sozkz-core-llama-50m-kk-base-v1 (RoPE/RMSNorm/SwiGLU, specialized corpus); Isabel-50M https://huggingface.co/MaliosDark/Isabel-50M (from-scratch edge); Quark https://huggingface.co/ThingAI/Quark-50m. No borrowed weights/code or comparative score claims.

Run from root (Node 22, Python 3.12, PyTorch CPU, NumPy, C compiler):
```sh
python scripts/bootstrap.py --only Student kifa B27 TriNet Vcorplus kokakola
mkdir runs
node scripts/full_data.mjs vendor/Vcorplus/data/v1 runs/full vendor/B27/cvnss.cjs cvnss 0 256
python -m tinykk.train --data runs/full --out runs/nano --profile nano --epochs 1 --batch 2
python -m tinykk.train --data runs/full --out runs/nano --profile nano --epochs 2 --batch 2 --resume
python -m tinykk.train --data runs/full --out runs/edge50 --profile edge50 --epochs 1 --batch 1
```
Use new output directories; QAT is a separate run flag from initialization in this trainer, not automatic float-to-QAT migration. 8GB target is a planning constraint; CI runner is not certified equivalent. Nano for MCU research; edge50 for Linux-class SBC, not typical ESP32 internal RAM. A 50M all-trit payload ideal ~10MB; embeddings and scales add overhead. Full runtime memory unmeasured.

## Integrated pilot additions
`silver.mjs` derives CVSS/plain restoration paths from original Vcorplus rows without human annotations; report uncovered/duplicate/refused separately. `tinykk.lattice_train` uses frozen neural LM edge scores + structured embeddings, CRF, byte teacher KL and on-policy restricted path reward; this is not an external teacher OPD. `tinykk.packed_model` exports row-packed T5 and executes all linear layers through native scalar C with INT8 activations; nonlinear layers and attention remain Torch. Compiler gate and full-corpus gate are separate manual workflows. Independent quality, actual KK FFI, SIMD, complete full corpus training, and formal proofs still required before final release. Tests do not establish quality or safety of all inputs.

## Audit and SDK
`audit_corpus.py` verifies all compressed/decompressed shard hashes and row/split totals without fitting on held-out data. `formal/TinyKkProofs.lean` states finite arithmetic codec properties; these do not prove the C/JS implementations. `restore.mjs` uses the trained structured ranker and frozen neural edge scorer with the actual upstream KiFa Viterbi/A* via nonnegative layer-shifted energies. `scripts/release_gate.py specs/release-evidence.example.json` intentionally fails while required evidence is absent. Do not substitute placeholders or auto-promote. Full independent assessment remains required.

## Calibration and local pipeline
Global CRF partition is used for supervised path NLL, candidate-path KL and on-policy sequence reward; teacher is a byte-count model on silver train text, not an external checkpoint. Select ranker weight only on validation (0 included, tie favors baseline). Test is reported after selection; pilot data has already been viewed and is not an independent scientific benchmark. `python scripts/run_cpu.py --out runs/local --profile nano --smoke` executes an explicitly bounded local pipeline; remove `--smoke` for complete train epoch. Edge50 may take substantial CPU compute. Native export performs post-training ternary quantization; compare quality after export before promoting. Compiler KK/FFI and refinement remain gates.
