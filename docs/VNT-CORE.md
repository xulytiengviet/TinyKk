# TinyKk v0.2 — CVNSS4.0 Neural Lattice Core

Independent research inspired by VAI-1.3 (Viettel AI/NVIDIA). Core implementation: TriNet spans + exact reverse candidates from the SHA-pinned converter + Student Transformer edge NLL + train-only bigram prior + upstream KiFa Viterbi/Dijkstra/A*. The state is the previous surface candidate, not the complete Transformer history. Thus dynamic programming is exact for the declared first-order cost, not globally optimal for unrestricted Transformer generation. Cost = mean next-token NLL of candidate given previous surface and separator + 0.35 smoothed lexical negative log probability. All edge costs nonnegative; A* uses the sum of layer minima, an admissible lower bound. Coefficient 0.35 is a fixed pilot choice, not tuned. CQN surface candidates are scored with the Student lossless codec (noncanonical variants fall back to bytes); token-normalized scores are a heuristic, not comparable calibrated probabilities. Literal punctuation, protected spans and unknown inputs are kept; lower-case restoration only in this pilot. No silent pruning of CVSS candidates; plain lexicon capped at build time. Candidate coverage is not guaranteed.

Vcorplus source sample is verified against pinned compressed shard hashes and row text hashes, retaining original split, group, attribution, license and URL. Pilot only, first shard per split and bounded row count, not representative of full 20M corpus. Train-only lexical statistics. Derived CVSS recovery pairs are selected only when the gold path exists, so exact-match evaluation is conditional on coverage; report count, not claim population accuracy. Existing synthetic smoke fixtures provide replay and short/long/choice coverage. Original VAI pipeline executes CPT, SFT short/long, constrained A/B/C RLVR, optional OPD, QAT. Teacher not supplied; OPD skipped. 256-token context, no real MTP. No full Vietnamese language quality or native-runtime claim.

KokaKola v0.2 pinned; its host AI tests and native trit/sequence library can be reused; native KK compilation/FFI remains separate. Never place user-uploaded converter in Git; existing B27 public blob matches exact SHA and can be used from pinned checkout. Respect original data licenses and attribution; generated training datasets and model weights are not automatically redistributable.

Run from root:
```sh
python scripts/bootstrap.py --only Student kifa B27 TriNet VAI Vcorplus kokakola
python scripts/vcor_sample.py --out runs/vcor-sample.jsonl --train 256 --eval 64
node scripts/build_vnt.mjs runs/vcor-sample.jsonl runs/vnt-data vendor/B27/cvnss.cjs
node --test tests/lattice.test.mjs
python train_tiny.py --data runs/vnt-data/dataset.json --out runs/vnt --steps 40 --rl-steps 20 --qat-steps 20 --batch 4
node scripts/lattice_cli.mjs vendor/B27/cvnss.cjs runs/vnt-data/lexicon.json runs/vnt/qat.json cvss "lij hoal"
node scripts/lattice_cli.mjs vendor/B27/cvnss.cjs runs/vnt-data/lexicon.json runs/vnt/qat.json eval runs/vnt-data/lattice-eval.json
```
Create runs directory via vcor_sample; use fresh paths for each run. For quality validation add representative stratified sampling, source-disjoint tests, full candidate coverage and CER/WER, seed repeats, compare Unicode/Syllable baseline, calibrate score on development only, and evaluate held-out test once. The pipeline is a research pilot, not a trained general LLM.

## Sequence RLVR
Optional --lattice-train / --lattice-steps performs actual complete candidate-path sampling, eight rollouts, slot accuracy reward, group advantage and clipped path likelihood-ratio updates before optional OPD and QAT. The learned policy is restricted to candidate paths. Inference uses a separate fixed lexical prior; not the same objective as path RL. The evaluation report contains aggregate counts, exact match and search expansions only; no republished source excerpts. Coverage is measured on attempted short phrases; conditional exact-match uses unique selected ambiguous challenges, not all source text.
