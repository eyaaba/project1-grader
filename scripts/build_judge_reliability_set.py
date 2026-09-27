import json
from pathlib import Path


SOURCE = Path("results/groq_system_v1_dev.jsonl")
OUTPUT = Path("data/judge_reliability.jsonl")


def main():

    rows = [
        json.loads(line)
        for line in SOURCE.open(
            "r",
            encoding="utf-8"
        )
        if line.strip()
    ]

    reliability = []

    # 10 GOOD examples: preserve correct answers
    for row in rows[:10]:
        reliability.append({
            "id": f"{row['id']}_good",
            "sql": row["sql"],
            "explanation": row["explanation"],
            "expected_grade": "GOOD",
            "construction": "original_correct_answer"
        })

    # 10 PARTIAL examples:
    # use deliberately incomplete but related explanations.
        # 10 PARTIAL examples:
    # Start from the correct explanation and explicitly
    # remove one important aspect by using a shortened
    # but still query-related explanation.
    for row in rows[10:20]:

        sql = row["sql"]

        # Deliberately describe only the basic retrieval,
        # while omitting filters/grouping/sorting/join/etc.
        if "SELECT" in sql.upper():

            selected_part = (
                sql.split("FROM")[0]
                .replace("SELECT", "")
                .strip()
            )

            explanation = (
                f"The query retrieves {selected_part} "
                f"from the database."
            )

        else:
            explanation = (
                "The query retrieves data from "
                "the database."
            )

        reliability.append({
            "id": f"{row['id']}_partial",
            "sql": row["sql"],
            "explanation": explanation,
            "expected_grade": "PARTIAL",
            "construction":
                "mostly_related_with_key_operation_omitted"
        })
    

    # 10 BAD examples:
    # explanation contradicts the query.
    for row in rows[20:30]:

        reliability.append({
            "id": f"{row['id']}_bad",
            "sql": row["sql"],
            "explanation":
                "This query deletes all records "
                "from the table and permanently "
                "removes the stored data.",
            "expected_grade": "BAD",
            "construction":
                "deliberately_incorrect_answer"
        })

    with OUTPUT.open(
        "w",
        encoding="utf-8"
    ) as f:

        for row in reliability:
            f.write(
                json.dumps(
                    row,
                    ensure_ascii=False
                )
                + "\n"
            )

    counts = {
        grade: sum(
            row["expected_grade"] == grade
            for row in reliability
        )
        for grade in [
            "GOOD",
            "PARTIAL",
            "BAD"
        ]
    }

    print(f"Created: {len(reliability)}")
    print(f"GOOD: {counts['GOOD']}")
    print(f"PARTIAL: {counts['PARTIAL']}")
    print(f"BAD: {counts['BAD']}")
    print(f"File: {OUTPUT}")


if __name__ == "__main__":
    main()