import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from harness.schema import validate_system_output


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY was not found in .env")

MODEL_NAME = "gemini-3.6-flash"
PROMPT_FILE = "prompts/system_v1.txt"
PROMPT_VERSION = "v1"

# Gemini free tier currently allows only a small number
# of requests per minute for this model.
REQUEST_DELAY_SECONDS = 15

# Number of attempts for temporary API failures.
MAX_RETRIES = 3


client = genai.Client(api_key=API_KEY)


# ============================================================
# PROMPT
# ============================================================

def load_prompt():
    with open(PROMPT_FILE, "r", encoding="utf-8") as f:
        return f.read()


# ============================================================
# SYSTEM CALL
# ============================================================

def run_system(sql_query):
    system_prompt = load_prompt()

    full_prompt = f"""
{system_prompt}

SQL query:
{sql_query}
"""

    start = time.perf_counter()
    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):

        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=full_prompt,
                config={
                    "temperature": 0,
                    "response_mime_type": "application/json",
                },
            )

            latency_ms = (
                time.perf_counter() - start
            ) * 1000

            raw_output = response.text

            # ------------------------------------------------
            # Parse JSON
            # ------------------------------------------------

            try:
                parsed_output = json.loads(raw_output)

            except json.JSONDecodeError:
                return {
                    "success": False,
                    "explanation": None,
                    "raw_output": raw_output,
                    "latency_ms": round(latency_ms, 2),
                    "attempts": attempt,
                    "error": "Invalid JSON",
                }

            # ------------------------------------------------
            # Validate schema
            # ------------------------------------------------

            if not validate_system_output(parsed_output):
                return {
                    "success": False,
                    "explanation": None,
                    "raw_output": raw_output,
                    "latency_ms": round(latency_ms, 2),
                    "attempts": attempt,
                    "error": "Schema validation failed",
                }

            # ------------------------------------------------
            # Successful result
            # ------------------------------------------------

            return {
                "success": True,
                "explanation": parsed_output["explanation"],
                "raw_output": raw_output,
                "latency_ms": round(latency_ms, 2),
                "attempts": attempt,
                "error": None,
            }

        except Exception as e:

            last_error = str(e)

            temporary_error = (
                "503" in last_error
                or "UNAVAILABLE" in last_error
                or "429" in last_error
                or "RESOURCE_EXHAUSTED" in last_error
            )

            # ------------------------------------------------
            # Retry temporary errors
            # ------------------------------------------------

            if temporary_error and attempt < MAX_RETRIES:

                # Rate-limit errors need a longer wait.
                if (
                    "429" in last_error
                    or "RESOURCE_EXHAUSTED" in last_error
                ):
                    wait_seconds = 65

                # Server errors use exponential backoff.
                else:
                    wait_seconds = 2 ** attempt

                print(
                    f"  temporary API error "
                    f"(attempt {attempt}/{MAX_RETRIES}), "
                    f"retrying in {wait_seconds}s..."
                )

                time.sleep(wait_seconds)
                continue

            # Non-temporary error or final attempt.
            break

    latency_ms = (
        time.perf_counter() - start
    ) * 1000

    return {
        "success": False,
        "explanation": None,
        "raw_output": None,
        "latency_ms": round(latency_ms, 2),
        "attempts": MAX_RETRIES,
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
# PREVIOUS RESULTS / RESUME
# ============================================================

def load_previous_results(output_path):
    """
    Load existing successful results.

    Failed results are not preserved because they should
    be retried on the next run.
    """

    successful_results = {}

    if not output_path.exists():
        return successful_results

    with output_path.open(
        "r",
        encoding="utf-8"
    ) as f:

        for line in f:

            if not line.strip():
                continue

            try:
                row = json.loads(line)

            except json.JSONDecodeError:
                continue

            if row.get("success") is True:
                successful_results[row["id"]] = row

    return successful_results


# ============================================================
# SAVE RESULTS
# ============================================================

def save_results(output_path, results):
    """
    Save one JSON object per line.
    """

    with output_path.open(
        "w",
        encoding="utf-8"
    ) as f:

        for row in results:

            f.write(
                json.dumps(
                    row,
                    ensure_ascii=False
                )
                + "\n"
            )


# ============================================================
# DATASET RUNNER
# ============================================================

def run_dataset(split="dev", limit=None):

    dataset = load_dataset(split)

    if limit is not None:
        dataset = dataset[:limit]

    output_path = Path(
        f"results/system_{PROMPT_VERSION}_{split}.jsonl"
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # Resume previous successful results
    # --------------------------------------------------------

    previous_successes = load_previous_results(
        output_path
    )

    results_by_id = dict(previous_successes)

    print()
    print("=" * 60)
    print("SQL EXPLANATION EVALUATION")
    print("=" * 60)

    print(f"Model: {MODEL_NAME}")
    print(f"Prompt: {PROMPT_VERSION}")
    print(f"Split: {split}")
    print(f"Dataset items: {len(dataset)}")
    print(
        f"Previous successful results: "
        f"{len(previous_successes)}"
    )

    remaining = [
        item
        for item in dataset
        if item["id"] not in previous_successes
    ]

    print(f"Items remaining: {len(remaining)}")
    print("-" * 60)

    # --------------------------------------------------------
    # Run missing/failed items
    # --------------------------------------------------------

    api_calls_made = 0

    for index, item in enumerate(
        dataset,
        start=1
    ):

        # Already successful from an earlier run.
        if item["id"] in previous_successes:

            print(
                f"[{index}/{len(dataset)}] "
                f"{item['id']} "
                f"-> SKIPPED (already successful)"
            )

            continue

        print(
            f"[{index}/{len(dataset)}] "
            f"{item['id']} "
            f"({item['category']})"
        )

        result = run_system(
            item["sql"]
        )

        api_calls_made += 1

        row = {
            "id": item["id"],
            "split": item["split"],
            "category": item["category"],
            "difficulty": item["difficulty"],
            "sql": item["sql"],
            "model": MODEL_NAME,
            "prompt_version": PROMPT_VERSION,
            **result,
        }

        results_by_id[item["id"]] = row

        # ----------------------------------------------------
        # Save after EVERY item
        # ----------------------------------------------------

        ordered_results = []

        for dataset_item in dataset:

            item_id = dataset_item["id"]

            if item_id in results_by_id:
                ordered_results.append(
                    results_by_id[item_id]
                )

        save_results(
            output_path,
            ordered_results
        )

        print(
            f"  success={result['success']} "
            f"latency={result['latency_ms']} ms "
            f"attempts={result['attempts']}"
        )

        # ----------------------------------------------------
        # Free-tier pacing
        # ----------------------------------------------------

        remaining_after_this = [
            dataset_item
            for dataset_item in dataset
            if dataset_item["id"]
            not in results_by_id
        ]

        if remaining_after_this:

            print(
                f"  waiting "
                f"{REQUEST_DELAY_SECONDS}s "
                f"for rate limit..."
            )

            time.sleep(
                REQUEST_DELAY_SECONDS
            )

    # ========================================================
    # FINAL SUMMARY
    # ========================================================

    final_results = [
        results_by_id[item["id"]]
        for item in dataset
        if item["id"] in results_by_id
    ]

    successful = sum(
        1
        for row in final_results
        if row["success"]
    )

    failed = sum(
        1
        for row in final_results
        if not row["success"]
    )

    latencies = [
        row["latency_ms"]
        for row in final_results
        if row["success"]
    ]

    if latencies:
        average_latency = (
            sum(latencies)
            / len(latencies)
        )
    else:
        average_latency = 0

    print()
    print("=" * 60)
    print("RUN COMPLETE")
    print("=" * 60)

    print(
        f"Dataset items: "
        f"{len(dataset)}"
    )

    print(
        f"Successful: "
        f"{successful}"
    )

    print(
        f"Failed: "
        f"{failed}"
    )

    print(
        f"API calls made this run: "
        f"{api_calls_made}"
    )

    print(
        f"Average successful latency: "
        f"{average_latency:.2f} ms"
    )

    print(
        f"Results saved to: "
        f"{output_path}"
    )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    # Development split only.
    # Do NOT use the test split while tuning prompts.
    run_dataset(split="dev")