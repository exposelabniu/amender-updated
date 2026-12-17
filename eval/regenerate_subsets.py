#!/usr/bin/env python3
"""Regenerate per-outcome subset CSVs from the batch results.

Thin, deterministic summarizer over logs/batch_results_2026.csv — it does NOT
run any exploit. It splits the recorded results into one CSV per reporting bucket
(see eval_config.yaml) under eval/subsets/, so the published results can be
inspected/diffed per category.

Usage:
    python eval/regenerate_subsets.py [--csv logs/batch_results_2026.csv]
                                      [--config eval/eval_config.yaml]
"""
import argparse, csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_config(path):
    """Minimal YAML reader for the flat config used here (no external deps)."""
    cfg, cur = {"buckets": {}}, None
    for raw in open(path, encoding="utf-8"):
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if not line.startswith(" "):
            key, _, val = line.partition(":")
            key = key.strip()
            if key == "buckets":
                cur = "buckets"
            else:
                cfg[key] = val.strip()
                cur = None
        elif cur == "buckets":
            s = line.strip()
            if s.startswith("- "):
                cfg["buckets"].setdefault(_last_bucket[0], []).append(s[2:].strip())
            else:
                b = s.split(":", 1)[0].strip()
                _last_bucket[0] = b
                cfg["buckets"][b] = []
    return cfg


_last_bucket = [None]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=None)
    ap.add_argument("--config", default=os.path.join(HERE, "eval_config.yaml"))
    a = ap.parse_args()

    cfg = load_config(a.config)
    csv_path = a.csv or os.path.normpath(os.path.join(HERE, cfg.get("csv", "../logs/batch_results_2026.csv")))
    out_dir = os.path.join(HERE, cfg.get("out_dir", "subsets"))
    os.makedirs(out_dir, exist_ok=True)

    outcome_to_bucket = {}
    for bucket, outcomes in cfg["buckets"].items():
        for o in outcomes:
            outcome_to_bucket[o] = bucket

    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames
        rows = list(reader)

    by_bucket = {}
    unmapped = set()
    for r in rows:
        b = outcome_to_bucket.get(r.get("outcome", ""), "other")
        if b == "other":
            unmapped.add(r.get("outcome", ""))
        by_bucket.setdefault(b, []).append(r)

    for bucket, brows in sorted(by_bucket.items()):
        out = os.path.join(out_dir, f"{bucket}.csv")
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=header)
            w.writeheader()
            w.writerows(brows)
        print(f"  {bucket:<11} {len(brows):>3}  -> {os.path.relpath(out)}")

    print(f"total rows: {len(rows)}")
    if unmapped:
        print("WARNING unmapped outcomes:", sorted(unmapped), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
