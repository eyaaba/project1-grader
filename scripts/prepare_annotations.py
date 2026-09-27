import json
from pathlib import Path


INPUT_FILE = Path(
    "results/groq_system_v1_dev.jsonl"
)

OUTPUT_1 = Path(
    "data/annotations_annotator1.jsonl"
)

OUTPUT_2 = Path(
    "data/annotations_annotator2.jsonl"
)


def load_results():
    rows = []

    with INPUT_FILE.open(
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


def create_annotation_file(
    rows,
    output_file,
    annotator
):

    with output_file.open(
        "w",
        encoding="utf-8"
    ) as f:

        for row in rows:

            annotation = {
                "id": row["id"],
                "sql": row["sql"],
                "explanation": row["explanation"],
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

    rows = load_results()

    create_annotation_file(
        rows,
        OUTPUT_1,
        "annotator_1"
    )

    create_annotation_file(
        rows,
        OUTPUT_2,
        "annotator_2"
    )

    print(
        f"Created {len(rows)} items "
        f"for annotator 1."
    )

    print(
        f"Created {len(rows)} items "
        f"for annotator 2."
    )


if __name__ == "__main__":
    main()