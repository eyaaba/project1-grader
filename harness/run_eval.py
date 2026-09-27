import argparse

from harness.runner_groq import run_dataset
from harness.judge import judge_file


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Run the complete Project 1 "
            "evaluation pipeline."
        )
    )

    parser.add_argument(
        "--split",
        choices=["dev", "test"],
        default="test",
        help="Dataset split to evaluate."
    )

    parser.add_argument(
        "--judge",
        action="store_true",
        help="Run the LLM judge after generation."
    )

    args = parser.parse_args()

    split = args.split

    system_output = (
        f"results/"
        f"groq_system_v1_{split}.jsonl"
    )

    judge_output = (
        f"results/"
        f"judge_v1_system_v1_{split}.jsonl"
    )

    print("=" * 60)
    print("PROJECT 1 EVALUATION")
    print("=" * 60)

    print(
        f"\nRunning system on "
        f"{split.upper()} split..."
    )

    run_dataset(
        split=split,
        output_file=system_output
    )

    if args.judge:

        print(
            "\nRunning LLM judge..."
        )

        judge_file(
            input_file=system_output,
            output_file=judge_output
        )

    print()
    print("=" * 60)
    print("EVALUATION COMPLETE")
    print("=" * 60)

    print(
        f"System results: {system_output}"
    )

    if args.judge:
        print(
            f"Judge results: {judge_output}"
        )


if __name__ == "__main__":
    main()