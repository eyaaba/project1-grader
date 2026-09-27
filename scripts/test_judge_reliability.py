import json
import time
from collections import Counter
from pathlib import Path

from harness.judge import judge_answer


INPUT = Path("data/judge_reliability.jsonl")
OUTPUT = Path("results/judge_reliability_v1.jsonl")


def main():

    rows = [
        json.loads(line)
        for line in INPUT.open(
            "r",
            encoding="utf-8"
        )
        if line.strip()
    ]

    results = []

    print()
    print("=" * 60)
    print("JUDGE RELIABILITY TEST")
    print("=" * 60)

    for i, row in enumerate(rows, start=1):

        print(
            f"[{i}/{len(rows)}] "
            f"{row['id']} "
            f"expected={row['expected_grade']}"
        )

        result = judge_answer(
            row["sql"],
            row["explanation"]
        )

        predicted = result["judge_grade"]

        correct = (
            result["judge_success"]
            and predicted
            == row["expected_grade"]
        )

        output_row = {
            **row,
            **result,
            "correct": correct
        }

        results.append(output_row)

        print(
            f"  predicted={predicted} "
            f"correct={correct}"
        )

        # Save continuously
        with OUTPUT.open(
            "w",
            encoding="utf-8"
        ) as f:

            for saved in results:
                f.write(
                    json.dumps(
                        saved,
                        ensure_ascii=False
                    )
                    + "\n"
                )

        time.sleep(2.2)

    successful = [
        r for r in results
        if r["judge_success"]
    ]

    correct_count = sum(
        r["correct"]
        for r in results
    )

    print()
    print("=" * 60)
    print("RELIABILITY RESULTS")
    print("=" * 60)

    print(f"Total: {len(results)}")
    print(
        f"Judge successful: "
        f"{len(successful)}"
    )

    print(
        f"Agreement: "
        f"{correct_count}/{len(results)} "
        f"({correct_count / len(results) * 100:.1f}%)"
    )

    print()
    print("EXPECTED -> PREDICTED")

    pairs = Counter(
        (
            r["expected_grade"],
            r["judge_grade"]
        )
        for r in results
    )

    grades = [
        "GOOD",
        "PARTIAL",
        "BAD"
    ]

    for expected in grades:

        for predicted in grades:

            print(
                f"{expected:7} -> "
                f"{predicted:7}: "
                f"{pairs[(expected, predicted)]}"
            )

    print()
    print(f"Results: {OUTPUT}")


if __name__ == "__main__":
    main()