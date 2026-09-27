import json
from pathlib import Path


SYSTEM_FILE = Path(
    "results/groq_system_v1_test.jsonl"
)

JUDGE_FILE = Path(
    "results/judge_v1_system_v1_test.jsonl"
)

# Groq pricing in USD per 1M tokens
SYSTEM_INPUT_PRICE = 0.075
SYSTEM_OUTPUT_PRICE = 0.30

JUDGE_INPUT_PRICE = 0.15
JUDGE_OUTPUT_PRICE = 0.60


def load_jsonl(path):
    with path.open("r", encoding="utf-8") as f:
        return [
            json.loads(line)
            for line in f
            if line.strip()
        ]


def token_cost(
    input_tokens,
    output_tokens,
    input_price,
    output_price
):
    return (
        input_tokens / 1_000_000 * input_price
        + output_tokens / 1_000_000 * output_price
    )


def main():

    system_rows = [
        row
        for row in load_jsonl(SYSTEM_FILE)
        if row.get("success")
    ]

    judge_rows = [
        row
        for row in load_jsonl(JUDGE_FILE)
        if row.get("judge_success")
    ]

    system_input = sum(
        row.get("input_tokens", 0)
        for row in system_rows
    )

    system_output = sum(
        row.get("output_tokens", 0)
        for row in system_rows
    )

    judge_input = sum(
        row.get("judge_input_tokens", 0)
        for row in judge_rows
    )

    judge_output = sum(
        row.get("judge_output_tokens", 0)
        for row in judge_rows
    )

    system_measured_cost = token_cost(
        system_input,
        system_output,
        SYSTEM_INPUT_PRICE,
        SYSTEM_OUTPUT_PRICE
    )

    judge_measured_cost = token_cost(
        judge_input,
        judge_output,
        JUDGE_INPUT_PRICE,
        JUDGE_OUTPUT_PRICE
    )

    n = len(system_rows)

    system_per_item = (
        system_measured_cost / n
    )

    judge_per_item = (
        judge_measured_cost / n
    )

    pipeline_per_item = (
        system_per_item
        + judge_per_item
    )

    print("=" * 60)
    print("PROJECT 1 - COST ANALYSIS")
    print("=" * 60)

    print("\nSYSTEM - GPT-OSS 20B")
    print(f"Measured items: {n}")
    print(f"Input tokens: {system_input}")
    print(f"Output tokens: {system_output}")
    print(
        f"Measured run cost: "
        f"${system_measured_cost:.6f}"
    )
    print(
        f"Modeled cost / 1,000 requests: "
        f"${system_per_item * 1000:.4f}"
    )

    print("\nJUDGE - GPT-OSS 120B")
    print(f"Measured items: {len(judge_rows)}")
    print(f"Input tokens: {judge_input}")
    print(f"Output tokens: {judge_output}")
    print(
        f"Measured run cost: "
        f"${judge_measured_cost:.6f}"
    )
    print(
        f"Modeled cost / 1,000 judged items: "
        f"${judge_per_item * 1000:.4f}"
    )

    print("\nCOMPLETE PIPELINE")
    print(
        f"Modeled cost / 1,000 items: "
        f"${pipeline_per_item * 1000:.4f}"
    )

    print(
        f"Modeled cost at 100x traffic "
        f"(100,000 items): "
        f"${pipeline_per_item * 100000:.2f}"
    )


if __name__ == "__main__":
    main()