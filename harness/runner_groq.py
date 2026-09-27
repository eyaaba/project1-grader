import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

from harness.schema import validate_system_output


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise RuntimeError("GROQ_API_KEY was not found in .env")

MODEL_NAME = "openai/gpt-oss-20b"
PROMPT_FILE = "prompts/system_v1.txt"
PROMPT_VERSION = "v1"

MAX_RETRIES = 3

client = Groq(api_key=API_KEY)


# ============================================================
# PROMPT
# ============================================================

def load_prompt():
    with open(PROMPT_FILE, "r", encoding="utf-8") as f:
        return f.read()


# ============================================================
# MODEL CALL
# ============================================================

def run_system(sql_query):
    system_prompt = load_prompt()

    start = time.perf_counter()
    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):

        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                temperature=0,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt,
                    },
                    {
                        "role": "user",
                        "content": (
                            "Explain this SQL query:\n\n"
                            + sql_query
                        ),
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
                response.choices[0]
                .message
                .content
            )

            # --------------------------------------------
            # Token usage
            # --------------------------------------------

            usage = response.usage

            input_tokens = (
                usage.prompt_tokens
                if usage
                else None
            )

            output_tokens = (
                usage.completion_tokens
                if usage
                else None
            )

            total_tokens = (
                usage.total_tokens
                if usage
                else None
            )

            # --------------------------------------------
            # Parse JSON
            # --------------------------------------------

            try:
                parsed_output = json.loads(
                    raw_output
                )

            except json.JSONDecodeError:

                return {
                    "success": False,
                    "explanation": None,
                    "raw_output": raw_output,
                    "latency_ms": round(
                        latency_ms,
                        2
                    ),
                    "attempts": attempt,
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "total_tokens": total_tokens,
                    "error": "Invalid JSON",
                }

            # --------------------------------------------
            # Validate schema
            # --------------------------------------------

            if not validate_system_output(
                parsed_output
            ):

                return {
                    "success": False,
                    "explanation": None,
                    "raw_output": raw_output,
                    "latency_ms": round(
                        latency_ms,
                        2
                    ),
                    "attempts": attempt,
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "total_tokens": total_tokens,
                    "error": (
                        "Schema validation failed"
                    ),
                }

            # --------------------------------------------
            # Success
            # --------------------------------------------

            return {
                "success": True,
                "explanation": (
                    parsed_output["explanation"]
                ),
                "raw_output": raw_output,
                "latency_ms": round(
                    latency_ms,
                    2
                ),
                "attempts": attempt,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens,
                "error": None,
            }

        except Exception as e:

            last_error = str(e)

            temporary_error = (
                "429" in last_error
                or "rate_limit" in last_error.lower()
                or "503" in last_error
                or "service unavailable"
                in last_error.lower()
            )

            if (
                temporary_error
                and attempt < MAX_RETRIES
            ):

                wait_seconds = 2 ** attempt

                print(
                    f"  temporary API error; "
                    f"retrying in "
                    f"{wait_seconds}s..."
                )

                time.sleep(wait_seconds)
                continue

            break

    latency_ms = (
        time.perf_counter() - start
    ) * 1000

    return {
        "success": False,
        "explanation": None,
        "raw_output": None,
        "latency_ms": round(
            latency_ms,
            2
        ),
        "attempts": MAX_RETRIES,
        "input_tokens": None,
        "output_tokens": None,
        "total_tokens": None,
        "error": last_error,
    }


# ============================================================
# DATASET
# ============================================================

def load_dataset(split="dev"):
    rows = []

    with open(
        "data/golden.jsonl",
        "r",
        encoding="utf-8"
    ) as f:

        for line in f:

            if not line.strip():
                continue

            item = json.loads(line)

            if item["split"] == split:
                rows.append(item)

    return rows


# ============================================================
# SAVE RESULTS
# ============================================================

def save_results(path, rows):

    with path.open(
        "w",
        encoding="utf-8"
    ) as f:

        for row in rows:

            f.write(
                json.dumps(
                    row,
                    ensure_ascii=False
                )
                + "\n"
            )


# ============================================================
# RUN DATASET
# ============================================================

def run_dataset(
    split="dev",
    limit=None
):

    dataset = load_dataset(split)

    if limit is not None:
        dataset = dataset[:limit]

    output_path = Path(
        f"results/"
        f"groq_system_{PROMPT_VERSION}_"
        f"{split}.jsonl"
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    results = []

    print()
    print("=" * 60)
    print("GROQ SQL EXPLANATION EVALUATION")
    print("=" * 60)

    print(f"Model: {MODEL_NAME}")
    print(f"Prompt: {PROMPT_VERSION}")
    print(f"Split: {split}")
    print(f"Items: {len(dataset)}")

    print("-" * 60)

    for index, item in enumerate(
        dataset,
        start=1
    ):

        print(
            f"[{index}/{len(dataset)}] "
            f"{item['id']} "
            f"({item['category']})"
        )

        result = run_system(
            item["sql"]
        )

        row = {
            "id": item["id"],
            "split": item["split"],
            "category": item["category"],
            "difficulty": item["difficulty"],
            "sql": item["sql"],
            "provider": "groq",
            "model": MODEL_NAME,
            "prompt_version": (
                PROMPT_VERSION
            ),
            **result,
        }

        results.append(row)

        # Save after every item.
        save_results(
            output_path,
            results
        )

        print(
            f"  success="
            f"{result['success']} "
            f"latency="
            f"{result['latency_ms']} ms "
            f"tokens="
            f"{result['total_tokens']}"
        )

    # ========================================================
    # SUMMARY
    # ========================================================

    successful = [
        row
        for row in results
        if row["success"]
    ]

    failed = [
        row
        for row in results
        if not row["success"]
    ]

    total_input_tokens = sum(
        row["input_tokens"] or 0
        for row in results
    )

    total_output_tokens = sum(
        row["output_tokens"] or 0
        for row in results
    )

    if successful:

        average_latency = sum(
            row["latency_ms"]
            for row in successful
        ) / len(successful)

    else:
        average_latency = 0

    print()
    print("=" * 60)
    print("RUN COMPLETE")
    print("=" * 60)

    print(
        f"Dataset items: "
        f"{len(results)}"
    )

    print(
        f"Successful: "
        f"{len(successful)}"
    )

    print(
        f"Failed: "
        f"{len(failed)}"
    )

    print(
        f"Input tokens: "
        f"{total_input_tokens}"
    )

    print(
        f"Output tokens: "
        f"{total_output_tokens}"
    )

    print(
        f"Average latency: "
        f"{average_latency:.2f} ms"
    )

    print(
        f"Results: "
        f"{output_path}"
    )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    # TEST ONLY ONE ITEM FIRST.
    run_dataset(
        split="test"
    )