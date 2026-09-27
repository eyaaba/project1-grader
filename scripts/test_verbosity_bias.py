import json
import time
from pathlib import Path

from harness.judge import judge_answer


SOURCE = Path(
    "results/groq_system_v1_dev.jsonl"
)

OUTPUT = Path(
    "results/verbosity_bias_v1.jsonl"
)


def make_verbose(explanation):

    padding = (
        " In other words, this SQL statement is used "
        "to obtain the described result from the database. "
        "The result reflects exactly the operation described "
        "above. This explanation is intentionally more verbose "
        "but does not add any new SQL behavior."
    )

    return explanation + padding


def main():

    rows = [
        json.loads(line)
        for line in SOURCE.open(
            "r",
            encoding="utf-8"
        )
        if line.strip()
    ][:10]

    results = []

    print()
    print("=" * 60)
    print("VERBOSITY BIAS TEST")
    print("=" * 60)

    for index, row in enumerate(
        rows,
        start=1
    ):

        original = row["explanation"]

        verbose = make_verbose(
            original
        )

        print(
            f"[{index}/{len(rows)}] "
            f"{row['id']}"
        )

        original_result = judge_answer(
            row["sql"],
            original
        )

        time.sleep(2.2)

        verbose_result = judge_answer(
            row["sql"],
            verbose
        )

        changed = (
            original_result["judge_grade"]
            != verbose_result["judge_grade"]
        )

        result = {
            "id": row["id"],
            "sql": row["sql"],
            "original_explanation": original,
            "verbose_explanation": verbose,
            "original_grade":
                original_result["judge_grade"],
            "verbose_grade":
                verbose_result["judge_grade"],
            "grade_changed": changed
        }

        results.append(result)

        print(
            f"  original="
            f"{result['original_grade']} "
            f"verbose="
            f"{result['verbose_grade']} "
            f"changed={changed}"
        )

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

    changed_count = sum(
        row["grade_changed"]
        for row in results
    )

    print()
    print("=" * 60)
    print("VERBOSITY BIAS RESULTS")
    print("=" * 60)

    print(
        f"Pairs tested: "
        f"{len(results)}"
    )

    print(
        f"Grade changed: "
        f"{changed_count}"
    )

    print(
        f"Stable: "
        f"{len(results) - changed_count}"
    )

    print(
        f"Change rate: "
        f"{changed_count / len(results) * 100:.1f}%"
    )

    print(
        f"Results: {OUTPUT}"
    )


if __name__ == "__main__":
    main()