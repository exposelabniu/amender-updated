# AMENDER — Automated OpenEMR CVE Reproduction Pipeline

AMENDER is a patch-grounded pipeline for reproducing and confirming OpenEMR
vulnerabilities in a **local lab**. For each CVE it provisions the required lab
state, synthesizes a read/confirm-only proof-of-concept from the advisory's patch
commit, generates a Metasploit auxiliary module, and runs correction loops until the
behavior is confirmed on a vulnerable build (and absent on a patched reference).

> ⚠️ **Scope / ethics.** Everything here targets a disposable OpenEMR lab on
> `localhost`. PoCs are read/confirm-only (benign markers such as `id`/`whoami` or a
> marker string; no destructive actions). Use only against systems you own or are
> explicitly authorized to test.

## Repository layout

```
skill/
  SKILL.md                  # the AMENDER pipeline spec (stages, rules, logging)
  helper/                   # Python helpers the pipeline uses
    stage0*.py              #   lab provisioning (admin / low-priv / OAuth / portal)
    oauth_*.py              #   OAuth/FHIR bearer + backend-services token helpers
    db_snapshot.py          #   snapshot/restore for read-safe destructive confirms
    browser_confirm.py      #   headless XSS confirmation
    generate_module.py, correct_*.py, run_poc.py, batch_*.py, metrics.py, ...
harvest/
  openemr_cve_harvest.py    # CVE/CVSS analysis + Metasploit-metadata harvesting
  openemr_cves.csv          # harvested OpenEMR CVE catalog (input)
lab/
  openemr-version-installer/  # skill: stand up any OpenEMR version on demand (local)
modules/
  auxiliary/*.rb            # generated Metasploit auxiliary modules (one per CVE)
pocs/
  synth_*.py / confirm_*.py # synthesized / confirmation PoCs (read-confirm only)
  cve_*.json               # per-CVE config (endpoint, params, confirm pattern, refs)
eval/
  run_eval.py               # tally recorded results by bucket (no exploits run)
  regenerate_subsets.py     # split logs/batch_results_2026.csv into per-outcome CSVs
  eval_config.yaml          # outcome -> bucket mapping
  evaluation_summary.md     # narrative evaluation summary
logs/
  batch_results_2026.csv    # one row per CVE (outcome, stage, module path, ...)
  reclassification_log.md   # "why deferred then, buildable now" history
  training/amender.jsonl    # per-attempt training log (reproducibility)
  metrics_*.{csv,md}        # token/metrics summaries
docs/
  dashboard.html            # results dashboard
```

## Quick start

```bash
# 1) deps
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt          # pandas, matplotlib, requests, PyJWT, cryptography, playwright

# 2) config (never commit real values)
cp .env.example .env && $EDITOR .env      # set AMENDER_PASSWORD, ANTHROPIC_API_KEY
set -a; . ./.env; set +a

# 3) summarize the recorded results
python eval/run_eval.py
python eval/regenerate_subsets.py         # writes eval/subsets/<bucket>.csv
```

The pipeline itself is documented in [`skill/SKILL.md`](skill/SKILL.md); the on-demand
version lab is in [`lab/openemr-version-installer/`](lab/openemr-version-installer/).

## Results (recorded)

From `logs/batch_results_2026.csv` (regenerate with `python eval/run_eval.py`):

| bucket | count | meaning |
|---|---|---|
| solved | 64 | confirmed live on a vulnerable build or via confirmed PoC |
| terminal | 2 | provably not reproducible in a local lab (reason recorded) |
| unresolved | 5 | pipeline ran but did not converge |
| skipped | 24 | no in-range local build available |

Solved / testable = **64/71 (90%)**. See `logs/reclassification_log.md` for cases that
moved from *deferred* to *confirmed* once the right fixture/reference build existed.

## Secrets

This repo is scrubbed of credentials. Passwords come from `AMENDER_PASSWORD`
(never written to a file), the LLM key from `ANTHROPIC_API_KEY`, and any
lab-registered OAuth client id/secret is redacted. The lab MariaDB uses the
`localhost`-only throwaway `root` password from the lab's docker-compose. Put real
values in `.env` (gitignored). Do not commit `sites/*/sqlconf.php` or `logs/oauth_*.json`.

## Credit

AMENDER / Rezwanul Haque (EXPOSE Lab). OpenEMR is © the OpenEMR project; CVE/patch
references link to the upstream advisories and commits.
