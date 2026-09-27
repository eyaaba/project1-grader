import json
from pathlib import Path


DEV_FILE = Path(
    "results/groq_system_v1_dev.jsonl"
)

TEST_FILE = Path(
    "results/groq_system_v1_test.jsonl"
)

OUTPUT_1 = Path(
    "data/annotations_annotator1.jsonl"
)

OUTPUT_2 = Path(
    "data/annotations_annotator2.jsonl"
)


def load_file(path):

    rows = []

    with path.open(
        "r",
        encoding="utf-8"
    ) as f:

        for line in f:

            if not line.strip():
                continue

            row = json.loads(line)

            if row["success"]:
                rows.append(row)

    return rows


def write_annotations(
    rows,
    path,
    annotator
):

    with path.open(
        "w",
        encoding="utf-8"
    ) as f:

        for row in rows:

            annotation = {
                "id": row["id"],
                "split": row["split"],
                "sql": row["sql"],
                "explanation":
                    row["explanation"],
                "annotator": annotator,
                "label": "",
                "reason": ""
            }

            f.write(
                json.dumps(
                    annotation,
                    ensure_ascii=False
                )
                + "\n"
            )


def main():

    dev = load_file(DEV_FILE)
    test = load_file(TEST_FILE)

    rows = dev + test

    if len(rows) != 160:
        raise RuntimeError(
            f"Expected 160 successful items, "
            f"found {len(rows)}."
        )

    write_annotations(
        rows,
        OUTPUT_1,
        "annotator_1"
    )

    write_annotations(
        rows,
        OUTPUT_2,
        "annotator_2"
    )

    print(f"DEV: {len(dev)}")
    print(f"TEST: {len(test)}")
    print(f"Total: {len(rows)}")

    print(
        "Annotator 1:",
        OUTPUT_1
    )

    print(
        "Annotator 2:",
        OUTPUT_2
    )


if __name__ == "__main__":
    main()