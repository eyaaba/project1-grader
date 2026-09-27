import json
import statistics
from pathlib import Path


SYSTEM_FILE = Path(
    "results/groq_system_v1_test.jsonl"
)

JUDGE_FILE = Path(
    "results/judge_v1_system_v1_test.jsonl"
)


def load_jsonl(path):
    with path.open("r", encoding="utf-8") as f:
        return [
            json.loads(line)
            for line in f
            if line.strip()
        ]


def percentile(values, p):
    values = sorted(values)

    if not values:
        return 0

    index = (len(values) - 1) * p
    lower = int(index)
    upper = min(lower + 1, len(values) - 1)

    weight = index - lower

    return (
        values[lower] * (1 - weight)
        + values[upper] * weight
    )


def main():

    system_rows = load_jsonl(SYSTEM_FILE)
    judge_rows = load_jsonl(JUDGE_FILE)

    successful_system = [
        r for r in system_rows
        if r.get("success")
    ]

    successful_judge = [
        r for r in judge_rows
        if r.get("judge_success")
    ]

    system_latencies = [
        r["latency_ms"]
        for r in successful_system
    ]

    judge_latencies = [
        r["judge_latency_ms"]
        for r in successful_judge
    ]

    system_input = sum(
        r.get("input_tokens", 0)
        for r in successful_system
    )

    system_output = sum(
        r.get("output_tokens", 0)
        for r in successful_system
    )

    judge_input = sum(
        r.get("judge_input_tokens", 0)
        for r in successful_judge
    )

    judge_output = sum(
        r.get("judge_output_tokens", 0)
        for r in successful_judge
    )

    grades = {
        "GOOD": 0,
        "PARTIAL": 0,
        "BAD": 0
    }

    for row in successful_judge:
        grade = row.get("judge_grade")

        if grade in grades:
            grades[grade] += 1

    print("=" * 60)
    print("FINAL TEST METRICS")
    print("=" * 60)

    print("\nSYSTEM")
    print(f"Items: {len(system_rows)}")
    print(f"Successful: {len(successful_system)}")
    print(
        f"Failed: "
        f"{len(system_rows) - len(successful_system)}"
    )

    print(
        f"Mean latency: "
        f"{statistics.mean(system_latencies):.2f} ms"
    )

    print(
        f"P50 latency: "
        f"{percentile(system_latencies, 0.50):.2f} ms"
    )

    print(
        f"P95 latency: "
        f"{percentile(system_latencies, 0.95):.2f} ms"
    )

    print(f"Input tokens: {system_input}")
    print(f"Output tokens: {system_output}")

    print("\nJUDGE")
    print(f"Successful: {len(successful_judge)}")

    print(
        f"Failed: "
        f"{len(judge_rows) - len(successful_judge)}"
    )

    print(
        f"Mean latency: "
        f"{statistics.mean(judge_latencies):.2f} ms"
    )

    print(
        f"P50 latency: "
        f"{percentile(judge_latencies, 0.50):.2f} ms"
    )

    print(
        f"P95 latency: "
        f"{percentile(judge_latencies, 0.95):.2f} ms"
    )

    print(f"Input tokens: {judge_input}")
    print(f"Output tokens: {judge_output}")

    print("\nJUDGE GRADES")

    total = len(successful_judge)

    for grade, count in grades.items():

        percentage = (
            count / total * 100
            if total
            else 0
        )

        print(
            f"{grade}: "
            f"{count}/{total} "
            f"({percentage:.1f}%)"
        )


if __name__ == "__main__":
    main()