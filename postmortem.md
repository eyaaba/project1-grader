# Project 1 Postmortem

## Overview

This project developed an evaluation harness for an AI system that explains SQL queries in plain English. The project included dataset construction, prompt versioning, structured output validation, an LLM judge, reliability and bias tests, latency and cost measurements, and human annotation.

## What Worked Well

The final evaluation pipeline successfully processed all 120 held-out TEST items without generation or judge failures.

Prompt V1 and Prompt V2 both received 40/40 GOOD ratings from Judge V1 on the DEV set. V1 was retained because it achieved the same observed judge result while requiring fewer tokens and showing lower latency.

The structured JSON schemas also made system and judge outputs easier to validate and analyze automatically.

## Main Problems Encountered

### 1. Gemini API Quota

Gemini was initially considered for the system evaluation.

During the DEV run, only 6 of 40 requests completed before API quota limits prevented completion. The errors included rate-limit restrictions and eventually a free-tier daily request quota.

Because the project needed to be completed within the same day, waiting for the daily quota reset was not practical.

The official experiment was therefore moved to Groq using `openai/gpt-oss-20b` for the SQL explanation system and `openai/gpt-oss-120b` for the judge.

The incomplete Gemini run was not mixed with the final Groq results.

### 2. Reliability Dataset Construction

The first version of the controlled judge reliability dataset produced only 63.3% agreement.

Inspection showed that some explanations intended to represent PARTIAL answers were too vague and could reasonably be classified as BAD.

The diagnostic dataset was corrected so that PARTIAL examples remained meaningfully related to the SQL query while deliberately omitting important operations.

After this correction, the judge agreed with 29 of 30 intended labels (96.7%).

This demonstrated that evaluator reliability depends not only on the judge prompt but also on the quality of the evaluation examples.

### 3. Prompt V2 Did Not Improve the DEV Score

Prompt V2 explicitly required coverage of tables, filters, joins, grouping, HAVING, sorting, subqueries, and other important SQL operations.

However, both V1 and V2 received 40/40 GOOD ratings on the DEV set.

V2 also consumed more tokens and had higher measured latency. Therefore, V1 was retained as the final system prompt.

This was a useful result because a longer and more explicit prompt did not automatically produce a measurable improvement.

## Judge Reliability and Bias

The controlled reliability diagnostic achieved 96.7% agreement with its intended labels.

A 10-pair position-bias diagnostic showed 0 observed inconsistencies after swapping answer order.

A 10-pair verbosity diagnostic showed 0 grade changes after adding redundant wording to otherwise correct answers.

These are small diagnostic samples. They provide evidence about the tested cases but do not prove that the judge is universally free from position or verbosity bias.

## Held-Out Evaluation

The final V1 system successfully generated explanations for all 120 TEST queries.

Judge V1 successfully evaluated all 120 outputs and rated all 120 as GOOD.

This result represents the LLM judge's assessment. Independent human annotation is used separately to estimate human-human and judge-human agreement.

## What I Would Improve

With more time, I would expand the judge stress tests with more subtle errors, especially explanations where only one SQL operation is slightly misrepresented.

I would also include more complex SQL queries involving nested subqueries, multiple joins, aliases, NULL behavior, and more advanced SQL constructs.

The bias experiments could also be expanded beyond 10 pairs to provide stronger evidence.

Finally, API quota availability should be checked before beginning large experimental runs so that provider changes do not need to be made during the experiment.

## Lessons Learned

The project showed that evaluation infrastructure is as important as the prompted system itself.

A high model score is not sufficient on its own. The evaluation process also needs structured outputs, reproducible measurements, versioned prompts, reliability checks, human comparison, failure analysis, and transparent cost and latency reporting.

It also demonstrated why held-out data should remain separate from prompt development and why evaluator results should be described precisely rather than treated automatically as ground-truth accuracy.