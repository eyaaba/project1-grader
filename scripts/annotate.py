import json
import sys
from pathlib import Path


VALID = {
    "g": "GOOD",
    "p": "PARTIAL",
    "b": "BAD"
}


def load_rows(path):

    with path.open(
        "r",
        encoding="utf-8"
    ) as f:

        return [
            json.loads(line)
            for line in f
            if line.strip()
        ]


def save_rows(path, rows):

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


def main():

    if len(sys.argv) != 2:

        print(
            "Usage:"
        )

        print(
            "python -m scripts.annotate 1"
        )

        print(
            "or"
        )

        print(
            "python -m scripts.annotate 2"
        )

        return

    annotator_number = sys.argv[1]

    if annotator_number not in {
        "1",
        "2"
    }:

        print(
            "Annotator must be 1 or 2."
        )

        return

    path = Path(
        f"data/"
        f"annotations_annotator"
        f"{annotator_number}.jsonl"
    )

    rows = load_rows(path)

    remaining = [
        i
        for i, row in enumerate(rows)
        if row["label"] == ""
    ]

    if not remaining:

        print(
            "All 160 items are already labelled."
        )

        return

    print()
    print("=" * 70)
    print(
        f"ANNOTATOR {annotator_number}"
    )
    print("=" * 70)

    print(
        "G = GOOD | "
        "P = PARTIAL | "
        "B = BAD | "
        "Q = Quit"
    )

    print(
        "Progress is saved after every answer."
    )

    for index in remaining:

        row = rows[index]

        completed = sum(
            bool(r["label"])
            for r in rows
        )

        print()
        print("=" * 70)

        print(
            f"Item {completed + 1}/"
            f"{len(rows)}"
        )

        print(
            f"ID: {row['id']} | "
            f"Split: {row['split']}"
        )

        print("-" * 70)

        print("SQL:")
        print(row["sql"])

        print()
        print("EXPLANATION:")
        print(row["explanation"])

        print("-" * 70)

        while True:

            choice = input(
                "Grade [G/P/B/Q]: "
            ).strip().lower()

            if choice == "q":

                save_rows(
                    path,
                    rows
                )

                print()
                print(
                    "Progress saved."
                )

                return

            if choice in VALID:
                break

            print(
                "Please enter "
                "G, P, B, or Q."
            )

        row["label"] = VALID[choice]

        # Optional reason for
        # PARTIAL/BAD only.
        if row["label"] in {
            "PARTIAL",
            "BAD"
        }:

            reason = input(
                "Short reason: "
            ).strip()

            row["reason"] = reason

        else:

            row["reason"] = ""

        save_rows(
            path,
            rows
        )

    print()
    print("=" * 70)
    print(
        "ANNOTATION COMPLETE"
    )
    print("=" * 70)

    print(
        f"160/160 labelled by "
        f"annotator {annotator_number}."
    )


if __name__ == "__main__":
    main()