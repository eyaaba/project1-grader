import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

from harness.schema import validate_judge_output


load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GROQ_API_KEY was not found in .env"
    )


JUDGE_MODEL = "openai/gpt-oss-120b"
JUDGE_PROMPT_FILE = "prompts/judge_v1.txt"

client = Groq(api_key=API_KEY)


def load_judge_prompt():
    with open(
        JUDGE_PROMPT_FILE,
        "r",
        encoding="utf-8"
    ) as f:
        return f.read()


def judge_answer(sql_query, explanation):

    judge_prompt = load_judge_prompt()

    user_message = f"""
SQL QUERY:
{sql_query}

AI EXPLANATION:
{explanation}
"""

    start = time.perf_counter()

    try:

        response = client.chat.completions.create(
            model=JUDGE_MODEL,
            temperature=0,
            messages=[
                {
                    "role": "system",
                    "content": judge_prompt,
                },
                {
                    "role": "user",
                    "content": user_message,
                },
            ],
            response_format={
                "type": "json_object"
            },
        )

        latency_ms = (
            time.perf_counter() - start
        ) * 1000

        raw_output = (
            response
            .choices[0]
            .message
            .content
        )

        usage = response.usage

        try:
            parsed = json.loads(raw_output)

        except json.JSONDecodeError:

            return {
                "judge_success": False,
                "judge_grade": None,
                "judge_reason": None,
                "judge_raw_output": raw_output,
                "judge_latency_ms": round(
                    latency_ms,
                    2
                ),
                "judge_input_tokens": (
                    usage.prompt_tokens
                    if usage
                    else None
                ),
                "judge_output_tokens": (
                    usage.completion_tokens
                    if usage
                    else None
                ),
                "judge_error": "Invalid JSON",
            }

        if not validate_judge_output(parsed):

            return {
                "judge_success": False,
                "judge_grade": None,
                "judge_reason": None,
                "judge_raw_output": raw_output,
                "judge_latency_ms": round(
                    latency_ms,
                    2
                ),
                "judge_input_tokens": (
                    usage.prompt_tokens
                    if usage
                    else None
                ),
                "judge_output_tokens": (
                    usage.completion_tokens
                    if usage
                    else None
                ),
                "judge_error":
                    "Schema validation failed",
            }

        return {
            "judge_success": True,
            "judge_grade": parsed["grade"],
            "judge_reason": parsed["reason"],
            "judge_raw_output": raw_output,
            "judge_latency_ms": round(
                latency_ms,
                2
            ),
            "judge_input_tokens": (
                usage.prompt_tokens
                if usage
                else None
            ),
            "judge_output_tokens": (
                usage.completion_tokens
                if usage
                else None
            ),
            "judge_error": None,
        }

    except Exception as e:

        latency_ms = (
            time.perf_counter() - start
        ) * 1000

        return {
            "judge_success": False,
            "judge_grade": None,
            "judge_reason": None,
            "judge_raw_output": None,
            "judge_latency_ms": round(
                latency_ms,
                2
            ),
            "judge_input_tokens": None,
            "judge_output_tokens": None,
            "judge_error": str(e),
        }


def test_judge():

    sql = """
SELECT name, grade
FROM students
ORDER BY grade DESC;
"""

    explanation = (
        "The query retrieves student names "
        "and grades and sorts them from "
        "highest grade to lowest."
    )

    result = judge_answer(
        sql,
        explanation
    )

    print(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False
        )
    )


def judge_file(
    input_file="results/groq_system_v1_test.jsonl",
    output_file="results/judge_v1_system_v1_test.jsonl"
):

    input_path = Path(input_file)
    output_path = Path(output_file)

    rows = []

    with input_path.open(
        "r",
        encoding="utf-8"
    ) as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))

    judged_rows = []

    print()
    print("=" * 60)
    print("LLM JUDGE EVALUATION")
    print("=" * 60)
    print(f"Judge: {JUDGE_MODEL}")
    print(f"Items: {len(rows)}")
    print("-" * 60)

    for index, row in enumerate(rows, start=1):

        print(
            f"[{index}/{len(rows)}] "
            f"{row['id']}"
        )

        if not row["success"]:

            result = {
                "judge_success": False,
                "judge_grade": None,
                "judge_reason": None,
                "judge_raw_output": None,
                "judge_latency_ms": 0,
                "judge_input_tokens": 0,
                "judge_output_tokens": 0,
                "judge_error":
                    "System generation failed"
            }

        else:
            result = judge_answer(
                row["sql"],
                row["explanation"]
            )

        judged_row = {
            "id": row["id"],
            "sql": row["sql"],
            "explanation": row["explanation"],
            "system_model": row["model"],
            "prompt_version":
                row["prompt_version"],
            "judge_model": JUDGE_MODEL,
            **result
        }

        judged_rows.append(judged_row)

        # Save continuously
        with output_path.open(
            "w",
            encoding="utf-8"
        ) as f:

            for saved_row in judged_rows:
                f.write(
                    json.dumps(
                        saved_row,
                        ensure_ascii=False
                    )
                    + "\n"
                )

        print(
            f"  grade="
            f"{result['judge_grade']} "
            f"latency="
            f"{result['judge_latency_ms']} ms"
        )

        # Gentle pacing for API limits
        time.sleep(2.2)

    successful = [
        r for r in judged_rows
        if r["judge_success"]
    ]

    good = sum(
        r["judge_grade"] == "GOOD"
        for r in successful
    )

    partial = sum(
        r["judge_grade"] == "PARTIAL"
        for r in successful
    )

    bad = sum(
        r["judge_grade"] == "BAD"
        for r in successful
    )

    print()
    print("=" * 60)
    print("JUDGE RUN COMPLETE")
    print("=" * 60)

    print(f"Items: {len(judged_rows)}")
    print(f"Judge successful: {len(successful)}")
    print(f"Judge failed: {len(judged_rows) - len(successful)}")

    print(
        f"GOOD: {good} "
        f"({good / len(successful) * 100:.1f}%)"
        if successful else "GOOD: 0"
    )

    print(
        f"PARTIAL: {partial} "
        f"({partial / len(successful) * 100:.1f}%)"
        if successful else "PARTIAL: 0"
    )

    print(
        f"BAD: {bad} "
        f"({bad / len(successful) * 100:.1f}%)"
        if successful else "BAD: 0"
    )

    print(f"Results: {output_path}")


if __name__ == "__main__":
    judge_file()