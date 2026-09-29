# CS496 AI Engineering — Project 1: The Grader

## Overview

This project builds an evaluation harness for an AI system that explains SQL queries in plain English. Since different explanations can express the same meaning, exact string matching is not suitable. We use human annotations and an LLM judge to evaluate the generated explanations.

## Dataset

We created 160 unique SQL queries: 40 DEV items and 120 held-out TEST items. They cover SELECT, WHERE, ORDER BY, aggregates, GROUP BY, HAVING, JOIN, subqueries and combined operations.

The labelling guide (`data/LABELLING_GUIDE.md`) defines three labels: GOOD, PARTIAL and BAD. The final labelled dataset is stored in `data/golden_labeled.jsonl`.

## Models

- **System:** Groq `openai/gpt-oss-20b`
- **Judge:** Groq `openai/gpt-oss-120b`

The system returns JSON containing an `explanation`. The judge returns JSON containing a `grade` and a `reason`. Both outputs are validated against fixed schemas.

## Setup

Run the following commands in PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a `.env` file containing:

```text
GROQ_API_KEY=your_key_here
```

## Run

Run the complete DEV evaluation:

```powershell
python -m harness.run_eval --split dev --judge
```

For the TEST split, replace `dev` with `test`. The final TEST results are already saved in the repository.

## Results

Two prompt versions were evaluated on DEV.

| Metric | V1 | V2 |
|---|---:|---:|
| Successful calls | 40/40 | 40/40 |
| Judge-rated GOOD | 40/40 | 40/40 |
| Input tokens | 8,495 | 11,375 |
| Output tokens | 4,210 | 4,842 |
| Median latency | 421.75 ms | 449.55 ms |
| p95 latency | 2,524.52 ms | 3,540.84 ms |

V1 was selected because V2 showed no improvement in observed judge grades while using more tokens and having higher latency.

### Held-Out TEST

- System success: 120/120
- Judge success: 120/120
- Judge-rated GOOD: 120/120
- System median latency: 2,349.36 ms
- Judge median latency: 645.85 ms

These are judge-rated results, not a claim of 100% accuracy.

## Human Evaluation

Two annotators independently labelled all 160 explanations.

- Human-human agreement: **158/160 (98.8%)**
- Cohen's kappa: **0.0000**
- Final resolved labels: **158 GOOD, 2 PARTIAL, 0 BAD**
- Judge-human agreement: **158/160 (98.8%)**
- Dropped items: **0**

The two disagreements involved unsupported assumptions about a price being in dollars and status values being codes. The judge rated both explanations GOOD, while the resolved human labels were PARTIAL.

Kappa was zero because of the extremely imbalanced label distribution and the lack of label variation from one annotator and the judge.

## Judge Reliability

A controlled diagnostic set of 30 examples produced **29/30 correct classifications (96.7%)**.

The two bias checks produced:

- Position bias: 0/10 inconsistencies after swapping answer order.
- Verbosity bias: 0/10 grade changes after adding redundant wording.

These small tests do not establish that the judge is completely free from bias.

## Cost Model

| Component | Estimated cost per 1,000 items |
|---|---:|
| System | $0.0474 |
| Judge | $0.1614 |
| Full pipeline | $0.2088 |

Estimated cost at 100× traffic (100,000 items): **$20.88**.

## Repository Structure

- `data/`: Golden dataset, human annotations and labelling guide.
- `harness/`: Runner, scorer, judge, schemas and cost analysis.
- `prompts/`: Versioned prompts and changelog.
- `results/`: Per-item evaluation results.
- `scripts/`: Dataset generation, annotation, agreement and bias tests.
- `report.pdf`: Final project report.
- `postmortem.md`: Problems encountered and lessons learned.

The TEST set was held out until prompt selection, and API keys are excluded through `.gitignore`.

## Contributions

- **Yosr:** Dataset construction, SQL query coverage and labelling guide.
- **Khalil:** Evaluation harness, output schemas and model integration.
- **Eya:** Prompt experiments, judge reliability and bias testing.
- **Mohamed:** Human evaluation, results analysis, cost model and documentation.

