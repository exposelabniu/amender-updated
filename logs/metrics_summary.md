# AMENDER metrics summary

- CVEs in report: **95**
- live_pass: **49** (51.6%)
- confirmed+ (incl. live): **63** (66.3%)
- first-pass rate: **95.2%** (60/63 of confirmed+ needed no M3/M5 correction)
- false-positives caught: **0** (a run/poc stage confirmed but the CVE did not end as a pass)
- mean attempts (M3+M5): **0.19** (over confirmed+ CVEs)
- wall-clock on >0s runs: mean **107.3s**, median **66.5s** (7 CVEs with a recorded run time)
- token usage recorded for: **0/95** CVEs (input=0, output=0); the rest are **not-recorded** (runs predate the llm_usage instrumentation — never fabricated)
- mean line-reuse: **2.9%** (8 CVEs with a saved source; patch-grounded rows compare vs the advisory because the raw patch is not stored locally)

## success rate by vuln class  (live_pass / confirmed+ / total)

| class | live_pass | confirmed+ | total | live% | confirmed+% |
|---|---|---|---|---|---|
| auth_bypass | 1 | 1 | 1 | 100% | 100% |
| authz_bypass | 15 | 18 | 19 | 79% | 95% |
| command_injection | 0 | 1 | 1 | 0% | 100% |
| file_read | 1 | 1 | 1 | 100% | 100% |
| file_write | 0 | 1 | 1 | 0% | 100% |
| idor | 9 | 12 | 12 | 75% | 100% |
| info_disclosure | 2 | 3 | 4 | 50% | 75% |
| open_redirect | 1 | 1 | 1 | 100% | 100% |
| path_traversal | 0 | 1 | 1 | 0% | 100% |
| rce | 0 | 1 | 1 | 0% | 100% |
| sqli | 8 | 8 | 10 | 80% | 80% |
| ssrf | 1 | 1 | 1 | 100% | 100% |
| unknown | 1 | 1 | 25 | 4% | 4% |
| xss | 10 | 13 | 16 | 62% | 81% |
| xxe | 0 | 0 | 1 | 0% | 0% |

per-CVE report: `logs/metrics_report.csv`
