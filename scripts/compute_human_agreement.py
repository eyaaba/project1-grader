import json
from pathlib import Path
from collections import Counter

ANNOTATOR_1 = Path("data/annotations_annotator1.jsonl")
ANNOTATOR_2 = Path("data/annotations_annotator2.jsonl")

VALID_LABELS = {"GOOD", "PARTIAL", "BAD", "G", "P", "B"}

NORMALIZE = {
    "GOOD": "GOOD",
    "G": "GOOD",
    "PARTIAL": "PARTIAL",
    "P": "PARTIAL",
    "BAD": "BAD",
    "B": "BAD",
}


def load_annotations(path):
    rows = {}

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue

            item = json.loads(line)

            item_id = item["id"]
            label = item.get("label")

            if label not in VALID_LABELS:
                raise ValueError(
                    f"Invalid or missing label for item {item_id} in {path}: {label}"
                )

            rows[item_id] = NORMALIZE[label]

    return rows


def cohen_kappa(labels1, labels2):
    n = len(labels1)

    observed = sum(a == b for a, b in zip(labels1, labels2)) / n

    counts1 = Counter(labels1)
    counts2 = Counter(labels2)

    categories = ["GOOD", "PARTIAL", "BAD"]

    expected = sum(
        (counts1[c] / n) * (counts2[c] / n)
        for c in categories
    )

    if expected == 1:
        return 1.0

    return (observed - expected) / (1 - expected)


def main():
    ann1 = load_annotations(ANNOTATOR_1)
    ann2 = load_annotations(ANNOTATOR_2)

    ids1 = set(ann1)
    ids2 = set(ann2)

    if ids1 != ids2:
        missing_1 = ids2 - ids1
        missing_2 = ids1 - ids2

        raise ValueError(
            f"Annotation files contain different IDs.\n"
            f"Missing from annotator 1: {sorted(missing_1)}\n"
            f"Missing from annotator 2: {sorted(missing_2)}"
        )

    ids = sorted(ids1)

    labels1 = [ann1[i] for i in ids]
    labels2 = [ann2[i] for i in ids]

    total = len(ids)

    agreements = sum(
        a == b for a, b in zip(labels1, labels2)
    )

    disagreements = [
        (item_id, ann1[item_id], ann2[item_id])
        for item_id in ids
        if ann1[item_id] != ann2[item_id]
    ]

    agreement_pct = agreements / total * 100
    kappa = cohen_kappa(labels1, labels2)

    print("=" * 70)
    print("HUMAN ANNOTATION AGREEMENT")
    print("=" * 70)

    print(f"Total items: {total}")
    print(f"Agreements: {agreements}")
    print(f"Disagreements: {len(disagreements)}")
    print(f"Exact agreement: {agreement_pct:.1f}%")
    print(f"Cohen's kappa: {kappa:.4f}")

    print("\nAnnotator 1 distribution:")
    for label, count in Counter(labels1).items():
        print(f"  {label}: {count}")

    print("\nAnnotator 2 distribution:")
    for label, count in Counter(labels2).items():
        print(f"  {label}: {count}")

    if disagreements:
        print("\nDISAGREEMENTS")
        print("-" * 70)

        for item_id, label1, label2 in disagreements:
            print(
                f"{item_id}: "
                f"Annotator 1 = {label1}, "
                f"Annotator 2 = {label2}"
            )
    else:
        print("\nNo disagreements.")

    print("=" * 70)


if __name__ == "__main__":
    main()