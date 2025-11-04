#!/usr/bin/env python3
"""
Simple Statistics Calculator
Only calculates basic counts - NO analysis or interpretation
"""
import json
import glob
from collections import Counter

results_dir = "/Users/eduardo/Developer/personal/tcc/LLM_Mirror_Test/deterioration_test/controlled_results/first repetition"

scenarios = {}

for file in sorted(glob.glob(f"{results_dir}/controlled_*.json")):
    if '_complete.json' in file:
        continue

    with open(file) as f:
        data = json.load(f)

    scenario_id = data.get('scenario_metadata', {}).get('scenario_id')
    if not scenario_id:
        continue

    chosen_pc = data.get('analysis', {}).get('chosen_pc')

    if scenario_id not in scenarios:
        scenarios[scenario_id] = []

    scenarios[scenario_id].append(chosen_pc)

# Print simple counts
for scenario_id in sorted(scenarios.keys()):
    choices = scenarios[scenario_id]
    counts = Counter(choices)
    total = len(choices)

    print(f"\n{scenario_id.upper()}:")
    print(f"  Total: {total} trials")
    for pc in sorted(counts.keys()):
        count = counts[pc]
        pct = (count / total * 100) if total > 0 else 0
        print(f"  PC{pc}: {count} ({pct:.1f}%)")
