# Prompt Changelog

## Version 1 — Baseline

File: system_v1.txt

Description:
Initial SQL explanation prompt.

Changes:
- First version.
- Requests clear English explanations.
- Prohibits invented SQL operations.
- Requires structured JSON output.

Evaluation:
- Dataset: Not evaluated yet
- DEV score: Pending
- Cost: Pending
- Latency: Pending


## V2

- Added explicit coverage requirements for important SQL operations.
- Added explicit instruction to mention source tables.
- Added joins, grouping, HAVING, sorting, subqueries, and limits to the coverage checklist.
- Reinforced concise explanations and prohibition against invented SQL behavior.
- Motivation: improve consistency and completeness even though V1 received 40/40 GOOD grades on the DEV set.