#!/bin/sh
# E13 deviation (PLAN.md, 2026-11-26): Llama-3.1-8B seeds 0-2, run locally with the relation pick capped at 256 tokens.
# Run from MLF/ with Ollama serving llama3.1:8b and nomic-embed-text on 127.0.0.1:11434.
set -u
OUT=bench/results/e13
for seed in 0 1 2; do
  for condition in "" "--error 0.1 --confirm 0.5"; do
    echo "== seed $seed condition '${condition}'"
    # shellcheck disable=SC2086 # condition is two flags or none
    py -3.11 -u bench/campaign_llm.py --seed "$seed" $condition --free-text --value --merge-keys --faithful \
      --chat-model llama3.1:8b --rewrite-model llama3.1:8b --answer-model llama3.1:8b --pick-cap 256 \
      --out "$OUT/campaign/xllama3.1" --cache "$OUT/cache_llama_local.sqlite" \
      --systems lww_all,lww_repeat10_block,mlf_trust_reward_adopted,record,record_noisy
    echo "== exit $?"
  done
done
