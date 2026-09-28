# CS496 AI Engineering — Project 1: The Grader

## Overview

This project builds an evaluation harness for an AI system that explains SQL queries in plain English.

Unlike exact-answer tasks, SQL explanations can be worded differently while preserving the same meaning. Therefore, evaluation uses human annotations and an LLM judge instead of exact string matching.

## Dataset

The dataset contains 160 unique SQL queries:

- 40 DEV
- 120 held-out TEST

It covers SELECT, WHERE, ORDER BY, aggregates, GROUP BY, HAVING, JOIN, subqueries, and combined queries.

Labels follow `data/LABELLING_GUIDE.md`:

- GOOD
- PARTIAL
- BAD

Final resolved data is stored in `data/golden_labeled.jsonl`.

## Models

**System:** Groq `openai/gpt-oss-20b`  
**Judge:** Groq `openai/gpt-oss-120b`

System output:

```json
{"explanation": "Plain-English explanation"}
```

Judge output:

```json
{"grade": "GOOD", "reason": "Short justification"}
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create `.env`:

```text
GROQ_API_KEY=your_key_here
```

## Run

Run the complete evaluation with:

```bash
python -m harness.run_eval --split dev --judge
```

or:

```bash
python -m harness.run_eval --split test --judge
```

## Results

Two prompt versions were evaluated on DEV.

| Metric | V1 | V2 |
|---|---:|---:|
| Successful | 40/40 | 40/40 |
| Judge-rated GOOD | 40/40 | 40/40 |
| p50 latency | 421.75 ms | 449.55 ms |
| p95 latency | 2524.52 ms | 3540.84 ms |

V1 was selected because V2 showed no observed improvement in judge grades while using more tokens and having higher latency.

### Held-Out TEST

- System success: 120/120
- Judge success: 120/120
- Judge-rated GOOD: 120/120
- System p50: 2349.36 ms
- System p95: 2582.98 ms
- Judge p50: 645.85 ms
- Judge p95: 1303.54 ms

The result is reported as **120/120 judge-rated GOOD**, not 100% accuracy.

## Human Evaluation

Two annotators independently labelled all 160 explanations.

- Human-human agreement: **158/160 (98.8%)**
- Cohen's kappa: **0.0000**
- Final resolved labels: **158 GOOD, 2 PARTIAL, 0 BAD**

The two disagreements involved small unsupported assumptions: describing an unspecified price as dollars and describing status values as status codes.

The low kappa despite high raw agreement is caused by the extremely imbalanced label distribution and lack of label variation from Annotator 2.

### Judge vs Human

- Agreement: **158/160 (98.8%)**
- Cohen's kappa: **0.0000**
- Dropped items: **0**

The judge rated the two human-PARTIAL cases as GOOD, showing that it can miss subtle unsupported assumptions.

## Judge Reliability

Controlled diagnostic set:

- 30 items
- 29/30 correct
- **96.7% agreement**

Bias tests:

- Position bias: **0/10 inconsistencies**
- Verbosity bias: **0/10 grade changes**

These are small controlled diagnostics and do not prove the absence of bias.

## Cost

Modeled API cost based on measured token usage:

| Component | Cost / 1,000 items |
|---|---:|
| System | $0.0474 |
| Judge | $0.1614 |
| Full pipeline | **$0.2088** |

Estimated cost at 100× traffic (100,000 items): **$20.88**.

## Repository

```text
data/       Golden set, annotations, labelling guide
harness/    Runner, scorer, judge, schema, cost analysis
prompts/    Versioned system and judge prompts
results/    Per-item evaluation results
scripts/    Dataset, annotation, agreement and bias tools
```

Prompts and changes are version-controlled, TEST was held out until prompt selection, and API keys are excluded through `.gitignore`.

See `postmortem.md` for problems encountered and lessons learned.