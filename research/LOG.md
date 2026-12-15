# Research log

## 2026-12-15, Wave 0 (director)
- Scaffolded the repository, conductor (`lab`), hooks, permissions, agent definitions, checker templates, schema, catalog skeleton, and test scaffold.
- Ran the spec §4.7 platform verification; results in reports/platform_verification.yaml.
- Recorded current-regime facts in research/regime/FACTS.yaml from a pilot research loop, with director spot checks.
- Wrote reports/CHECKPOINT_0.md. Stopped for Gate 0.

## 2026-12-15, governance change (director)
- Arsh directed: no human in the loop for the build; the director approves gates. Set governance/approval_mode.yaml to director_auto, added code checks per gate (governance/waves.yaml, src/gates/checks.py), and documented the change in GOVERNANCE.md. Hard limits unchanged: no trades, brokerage, purchases or paid data, no fabricated data.
