# CS496 AI Engineering — Project 1: The Grader

## Task

This project builds an evaluation harness for an AI system that explains SQL queries in plain English.

Unlike Project 0's unit-conversion task, SQL explanations do not have one exact correct string. Different explanations can express the same meaning. Therefore, exact-match evaluation is not appropriate. This project uses human labels and an LLM judge based on a fixed labelling guide.

## Dataset

The dataset contains 160 unique SQL queries:

- 40 DEV items
- 120 held-out TEST items

The queries cover:

- SELECT
- WHERE
- ORDER BY
- aggregate functions
- GROUP BY
- HAVING
- JOIN
- subqueries
- combined operations

The dataset is stored in:

`data/golden.jsonl`

The human evaluation labels are:

- GOOD
- PARTIAL
- BAD

The complete criteria are documented in:

`data/LABELLING_GUIDE.md`

## Models

### System

Provider: Groq  
Model: `openai/gpt-oss-20b`

The system receives an SQL query and returns a JSON object:

```json
{
  "explanation": "Plain-English explanation"
}