#!/bin/sh
set -eu
python scripts/bootstrap.py
node scripts/ecosystem.mjs
node scripts/prepare.cjs data/smoke.jsonl runs/unicode unicode
python train_tiny.py --data runs/unicode/dataset.json --out runs/smoke --steps 2 --rl-steps 2 --qat-steps 2 --batch 2
