#!/usr/bin/env python3
"""Summarize AMENDER results: per-bucket tallies from the batch CSV, plus
attempt/iteration stats from the training log. Deterministic; runs no exploits.

Usage:
    python eval/run_eval.py [--csv logs/batch_results_2026.csv]
                            [--jsonl logs/training/amender.jsonl]
                            [--config eval/eval_config.yaml]
"""
import argparse, csv, json, os, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
from regenerate_subsets import load_config  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=None)
    ap.add_argument("--jsonl", default=None)
    ap.add_argument("--config", default=os.path.join(HERE, "eval_config.yaml"))
    a = ap.parse_args()

    cfg = load_config(a.config)
    csv_path = a.csv or os.path.normpath(os.path.join(HERE, cfg.get("csv", "../logs/batch_results_2026.csv")))
    jsonl_path = a.jsonl or os.path.normpath(os.path.join(HERE, cfg.get("jsonl", "../logs/training/amender.jsonl")))

    o2b = {o: b for b, os_ in cfg["buckets"].items() for o in os_}
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))

    outcomes = Counter(r["outcome"] for r in rows)
    buckets = Counter(o2b.get(r["outcome"], "other") for r in rows)

    print("== AMENDER results summary ==")
    print(f"CVEs recorded: {len(rows)}")
    print("\nby bucket:")
    for b in ["solved", "terminal", "unresolved", "skipped", "other"]:
        if buckets.get(b):
            print(f"  {b:<11} {buckets[b]:>3}")
    print("\nby raw outcome:")
    for o, n in outcomes.most_common():
        print(f"  {o:<18} {n:>3}")

    solved = buckets.get("solved", 0)
    testable = len(rows) - buckets.get("skipped", 0)
    if testable:
        print(f"\nsolved / testable = {solved}/{testable} = {100*solved/testable:.0f}%")

    if os.path.exists(jsonl_path):
        attempts = 0
        per_cve = Counter()
        for line in open(jsonl_path, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            try:
                e = json.loads(line)
            except Exception:
                continue
            attempts += 1
            if e.get("cve"):
                per_cve[e["cve"]] += 1
        print(f"\ntraining-log entries: {attempts} across {len(per_cve)} CVEs"
              f" (avg {attempts/max(1,len(per_cve)):.1f} attempts/CVE)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
