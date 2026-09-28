import json
from pathlib import Path
from collections import Counter

GOLDEN_PATH = Path("data/golden_labeled.jsonl")

JUDGE_FILES = [
    Path("results/judge_v1_system_v1_dev.jsonl"),
    Path("results/judge_v1_system_v1_test.jsonl"),
]

LABELS = ["GOOD", "PARTIAL", "BAD"]


def load_jsonl(path):
    rows = []

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))

    return rows


def cohen_kappa(labels1, labels2):
    n = len(labels1)

    observed = sum(
        a == b for a, b in zip(labels1, labels2)
    ) / n

    counts1 = Counter(labels1)
    counts2 = Counter(labels2)

    expected = sum(
        (counts1[label] / n) * (counts2[label] / n)
        for label in LABELS
    )

    if expected == 1:
        return 1.0

    return (observed - expected) / (1 - expected)


def main():
    golden_rows = load_jsonl(GOLDEN_PATH)

    human = {
        row["id"]: row["resolved_label"]
        for row in golden_rows
    }

    judge = {}

    for path in JUDGE_FILES:
        rows = load_jsonl(path)

        for row in rows:
            item_id = row["id"]

            grade = row.get("grade")

            if grade is None:
                grade = row.get("judge_grade")

            if grade in LABELS:
                judge[item_id] = grade

    common_ids = sorted(set(human) & set(judge))

    dropped_human = sorted(set(human) - set(judge))
    dropped_judge = sorted(set(judge) - set(human))

    human_labels = [human[i] for i in common_ids]
    judge_labels = [judge[i] for i in common_ids]

    agreements = sum(
        h == j
        for h, j in zip(human_labels, judge_labels)
    )

    total = len(common_ids)

    if total == 0:
        raise ValueError("No matching human and judge items found.")

    agreement_pct = agreements / total * 100
    kappa = cohen_kappa(human_labels, judge_labels)

    print("=" * 70)
    print("JUDGE VS HUMAN AGREEMENT")
    print("=" * 70)

    print(f"Human-labelled items: {len(human)}")
    print(f"Judge-labelled items: {len(judge)}")
    print(f"Compared items: {total}")

    print(f"\nAgreements: {agreements}")
    print(f"Disagreements: {total - agreements}")
    print(f"Exact agreement: {agreement_pct:.1f}%")
    print(f"Cohen's kappa: {kappa:.4f}")

    print("\nResolved human distribution:")
    for label in LABELS:
        print(f"  {label}: {human_labels.count(label)}")

    print("\nJudge distribution:")
    for label in LABELS:
        print(f"  {label}: {judge_labels.count(label)}")

    if dropped_human:
        print("\nHuman items dropped because no valid judge grade:")
        for item_id in dropped_human:
            print(f"  {item_id}")

    if dropped_judge:
        print("\nJudge items dropped because no human label:")
        for item_id in dropped_judge:
            print(f"  {item_id}")

    disagreements = [
        (item_id, human[item_id], judge[item_id])
        for item_id in common_ids
        if human[item_id] != judge[item_id]
    ]

    if disagreements:
        print("\nDISAGREEMENTS")
        print("-" * 70)

        for item_id, human_label, judge_label in disagreements:
            print(
                f"{item_id}: "
                f"Human = {human_label}, "
                f"Judge = {judge_label}"
            )

    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()