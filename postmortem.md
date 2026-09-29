# Project 1 Postmortem

## Overview

For this project, we developed an evaluation harness for an AI system that explains SQL queries in plain English. We created a dataset, tested two system prompts, implemented an LLM judge, and measured reliability, agreement, latency and cost.

## What Worked Well

The final evaluation pipeline successfully processed all 120 held-out TEST items without generation or judge failures.

Both system prompts received 40/40 GOOD ratings on DEV. We kept V1 because it achieved the same observed judge result while using fewer tokens and showing lower latency.

Using fixed JSON schemas also made it easier to validate outputs, identify errors and save consistent results.

## Problems Encountered

### 1. Gemini API Quota

We initially tried Gemini for the system evaluation. During the full DEV run, only 6 of 40 requests succeeded before free-tier quota restrictions prevented us from completing the experiment.

We switched to Groq, using `openai/gpt-oss-20b` for the system and `openai/gpt-oss-120b` for the judge. We kept the incomplete Gemini results separate from our official evaluation.

This taught us to check API quotas before starting large experimental runs.

### 2. Building the Reliability Dataset

Our first controlled judge reliability dataset produced only 63.3% agreement with the intended labels.

After reviewing the examples, we found that some intended PARTIAL explanations were too vague and could reasonably be classified as BAD.

We revised the diagnostic examples so that PARTIAL answers remained related to the SQL query but omitted meaningful information. The corrected diagnostic produced 29/30 agreement (96.7%).

We learned that the quality of evaluation examples is just as important as the judge prompt.

### 3. Prompt V2 Did Not Improve Results

We created V2 to make the model check SQL components more explicitly, including filters, joins, grouping, sorting and subqueries.

However, both V1 and V2 received 40/40 GOOD ratings on DEV. V2 also required more tokens and had higher latency, so we retained V1.

This showed us that a longer prompt does not necessarily produce better results.

### 4. Human and Judge Disagreements

Two human annotators reviewed all 160 explanations and agreed on 158 items (98.8%). After resolving the two disagreements, the final dataset contained 158 GOOD and 2 PARTIAL labels.

The LLM judge also agreed with the resolved human labels on 158/160 items (98.8%). However, it rated both human-PARTIAL explanations as GOOD.

One explanation assumed that a price was in dollars. Another described unspecified status values as status codes. These cases showed that the judge can miss small unsupported assumptions.

Cohen's kappa was 0.0000 for both comparisons because the labels were extremely imbalanced and one annotator, like the judge, assigned GOOD to every item. We therefore reported raw agreement alongside kappa.

## Judge Bias Checks

We tested position bias by swapping the order of correct and incorrect explanations in 10 pairs. All 10 decisions remained consistent.

We tested verbosity bias by adding unnecessary wording to 10 correct explanations. None of the grades changed.

These results were encouraging, but the samples were small and cannot prove that the judge has no bias.

## What We Would Improve

With more time, we would add more challenging SQL queries and deliberately flawed explanations, especially PARTIAL and BAD examples.

We would also increase the number of position and verbosity test cases, improve the judge's sensitivity to unsupported assumptions, and check provider quotas before running experiments.

## Lessons Learned

The main lesson was that a high model score is not enough. An evaluation system also needs reliable datasets, clear labelling rules, structured outputs, versioned prompts, human validation and documented failure cases.

Our final system completed all 120 TEST items and received 120/120 GOOD ratings from the judge. However, human evaluation revealed two subtle mistakes the judge missed. This reminded us that automated evaluation is useful but should not be treated as perfect ground truth.