# Results

60 runs per scenario, random targets (including N8), seeds 1000 and up (not used for tuning), judged at tick 45.

| Scenario | Method | Attackers caught | Honest nodes flagged at end | Runs with any honest node ever flagged | Median ticks to first flag |
| --- | --- | --- | --- | --- | --- |
| clean | Sentinel | n/a | 0 | 0/60 | n/a |
| clean | Model alone | n/a | 13 | 59/60 | n/a |
| stealth | Sentinel | 49/60 (82%) | 0 | 0/60 | 5 |
| stealth | Model alone | 60/60 (100%) | 76 | 60/60 | 4.0 |
| loud | Sentinel | 60/60 (100%) | 1 | 33/60 | 5.0 |
| loud | Model alone | 60/60 (100%) | 8 | 59/60 | 1.0 |
| framing | Sentinel | n/a | 1 | 2/60 | n/a |
| framing | Model alone | n/a | 40 | 60/60 | n/a |
| collusion | Sentinel | 94/120 (78%) | 8 | 18/60 | 5.0 |
| collusion | Model alone | 113/120 (94%) | 120 | 60/60 | 5.0 |
