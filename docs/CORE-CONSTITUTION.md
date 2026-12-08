# TinyKk Core Constitution — version 1

Freeze the meaning of language IDs and wire contracts, not trainable weights or the choice of algorithm. Normative source: SHA-pinned CVNSS4.0 Audit-Safe converter, structured ABI 2. The Torch-free linguistic core uses read-only rule tables and exact ordered surface mappings. The SHA-256 of canonical UTF-8 JSON rows binds surface, four IDs, CVN, CVSS and provenance across all 23,361 formal lowercase surfaces; CI and ranker entry points verify it. Case policy is separately fingerprinted and tested. This is orthography, not all Vietnamese speech or semantics. Python read-only containers are engineering guards, not a sandbox or defense against arbitrary code execution. No claim that every behavior is formally verified.

## Layers and ownership

| Layer | Owner | Change policy |
|---|---|---|
| Linguistic core | linguistic.py, cvnss_rules.v1.json, core_contract.py | immutable per ABI; new version for changed IDs or meaning |
| Token/codec | pinned Student/B27/Tokenizer | separate ABI; no silent tokenizer replacement |
| Candidate graph | TriNet, core/universal.mjs | constraints stable; lexicon and candidate generators evolve |
| Search | KiFa | preserve declared objective and exactness domain; implementation may evolve |
| Learning | structured.py, model.py, train.py | weights, architectures, objectives evolve under model fingerprints |
| Runtime | native/, KokaKola | ABI conformance; backend replaceable |
| Data | Vcorplus | versioned datasets; no validation/test fitting |

The semantic row ID is fixed, its residual vector is trainable. New words can be represented by OOV bytes and external lexicons without changing the old inventory. If extending the formal inventory itself, publish new ABI and explicit crosswalk; do not reassign old rows. Do not freeze every bug forever: correct with a new version and preserve old reader compatibility.

## Companion library interfaces (proposals unless already integrated)

See ecosystem registry. Core must not import optional speech, UI, hardware, remote API, or RAG dependencies. Optional adapters exchange versioned JSON or typed arrays, declare input/output domain, provenance, resource limits and license. Never dynamically execute a plugin based on untrusted data. Core import requires only Python standard library; neural module uses Torch. Existing pinned upstreams remain unchanged. Add libraries only after per-library conformance; registry is documentation, not proof of compatibility.

## Evolution gates

1. Verify complete feature mapping and converter parity.
2. Check stable ABI / deterministic IDs and legacy ranker compatibility.
3. Train and evaluate adaptive layers separately; preserve baseline comparison.
4. Check target memory/latency, security and license before optional integration.

`python -m tinykk.core_contract --verify` prints the core contract; add `--rows` for the full portable mapping. Checkpoint fingerprints remain compatible with exact previous ABI 2, with supplemental contract mandatory on newly created rankers. No final production certification.

### ViNano companion adapter
ViNano v0.2.3 vendors the frozen linguistic core and exposes an explicit CQN/feature interchange. No dependency from TinyKk core back into ViNano. Existing ViNano hashed embedding and model ABI remain separate; a future structured neural architecture needs its own fingerprint and training. See registry and pinned external contract. Status of conformance tests must be checked separately.
