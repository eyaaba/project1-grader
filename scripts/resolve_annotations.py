import json
from pathlib import Path

ANN1_PATH = Path("data/annotations_annotator1.jsonl")
ANN2_PATH = Path("data/annotations_annotator2.jsonl")
OUTPUT_PATH = Path("data/golden_labeled.jsonl")

NORMALIZE = {
    "G": "GOOD",
    "GOOD": "GOOD",
    "P": "PARTIAL",
    "PARTIAL": "PARTIAL",
    "B": "BAD",
    "BAD": "BAD",
}


def load(path):
    rows = {}

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                item = json.loads(line)
                rows[item["id"]] = item

    return rows


def normalize(label):
    return NORMALIZE.get(label)


def main():
    ann1 = load(ANN1_PATH)
    ann2 = load(ANN2_PATH)

    if set(ann1) != set(ann2):
        raise ValueError("Annotator files do not contain the same item IDs.")

    resolved_rows = []
    disagreements = []

    for item_id in sorted(ann1):
        a = ann1[item_id]
        b = ann2[item_id]

        label1 = normalize(a.get("label"))
        label2 = normalize(b.get("label"))

        if not label1 or not label2:
            raise ValueError(
                f"Missing/invalid annotation for item {item_id}"
            )

        if label1 == label2:
            resolved_label = label1
            resolution_reason = "Annotators agreed."
        else:
            print("\n" + "=" * 70)
            print(f"ITEM: {item_id}")
            print("=" * 70)

            print("\nSQL:")
            print(a["sql"])

            print("\nEXPLANATION:")
            print(a["explanation"])

            print(f"\nAnnotator 1: {label1}")
            print(f"Annotator 2: {label2}")

            while True:
                choice = input(
                    "\nResolved label [G/P/B]: "
                ).strip().upper()

                if choice in {"G", "P", "B"}:
                    break

                print("Please enter G, P, or B.")

            resolved_label = NORMALIZE[choice]

            resolution_reason = input(
                "Short resolution reason: "
            ).strip()

            disagreements.append(item_id)

        resolved_rows.append({
            "id": item_id,
            "split": a["split"],
            "sql": a["sql"],
            "explanation": a["explanation"],
            "annotator1_label": label1,
            "annotator2_label": label2,
            "resolved_label": resolved_label,
            "resolution_reason": resolution_reason,
        })

    with OUTPUT_PATH.open("w", encoding="utf-8") as f:
        for row in resolved_rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("\n" + "=" * 70)
    print("RESOLUTION COMPLETE")
    print("=" * 70)
    print(f"Items: {len(resolved_rows)}")
    print(f"Disagreements resolved: {len(disagreements)}")
    print(f"Output: {OUTPUT_PATH}")
    print("=" * 70)


if __name__ == "__main__":
    main()