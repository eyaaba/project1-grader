# Labelling Guide — SQL Query Explanation

## Task

Given an SQL query, the system must explain in plain English what the query does.

The explanation does not need to follow a specific wording. It should accurately describe the important operations performed by the query.

## Evaluation Criteria

Each response is evaluated using four criteria.

### 1. Correctness

The explanation must correctly describe the SQL query.

Good:
"The query retrieves all employees whose salary is greater than 3000."

Bad:
"The query retrieves employees whose salary is less than 3000."

### 2. Completeness

The explanation should mention the important operations in the query, such as:

- selected columns
- filtering conditions
- joins
- grouping
- aggregation
- sorting
- limits
- subqueries when relevant

Minor implementation details do not need to be explained.

Good:
"The query retrieves employee names with salaries above 3000 and sorts them from highest to lowest salary."

Incomplete:
"The query retrieves employees with salaries above 3000."

The second explanation misses the sorting operation.

### 3. No Hallucination

The explanation must not claim that the query performs operations that are not present.

Bad:
"The query calculates the average salary of employees."

This is incorrect if the SQL query contains no AVG operation.

### 4. Clarity

The explanation should be understandable to someone with basic database knowledge.

It should avoid unnecessary SQL jargon when a simpler explanation is possible.

---

## Final Labels

Each response receives one of three labels.

### GOOD

The explanation is correct, sufficiently complete, clear, and contains no important invented information.

Minor wording differences are acceptable.

### PARTIAL

The main purpose of the query is understood, but the explanation contains a minor error or misses an important secondary operation.

Examples:

- Correct filtering but missing ORDER BY.
- Correct JOIN explanation but missing a selected field.
- Correct overall purpose with a small imprecision.

### BAD

The explanation substantially misunderstands the query.

Examples:

- Reverses a condition.
- Describes the wrong tables.
- Invents an aggregation.
- Misses the main purpose of the query.
- Gives an explanation unrelated to the SQL query.

---

## Labelling Procedure

Each item must be labelled independently by two human annotators.

Annotators should not see the other person's label before submitting their own.

For each item, record:

- annotator_1_label
- annotator_2_label

Allowed values:

GOOD
PARTIAL
BAD

If both annotators give the same label, that becomes the human reference label.

If they disagree, they discuss the item and assign an agreed final label.

The original two labels must still be preserved so inter-annotator agreement can be measured.

---

## Examples

### Example 1

SQL:

SELECT name
FROM employees
WHERE salary > 3000;

Response:

"Returns the names of employees whose salary is greater than 3000."

Label: GOOD

### Example 2

SQL:

SELECT name
FROM employees
WHERE salary > 3000
ORDER BY salary DESC;

Response:

"Returns employees earning more than 3000."

Label: PARTIAL

Reason: The response correctly explains the filter but does not mention that the results are sorted by salary in descending order.

### Example 3

SQL:

SELECT COUNT(*)
FROM orders;

Response:

"Displays all orders stored in the database."

Label: BAD

Reason: The query counts the orders rather than displaying every order.