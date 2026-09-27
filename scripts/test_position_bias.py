import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GROQ_API_KEY was not found."
    )


MODEL = "openai/gpt-oss-120b"

PROMPT_FILE = Path(
    "prompts/pairwise_judge_v1.txt"
)

SOURCE = Path(
    "results/groq_system_v1_dev.jsonl"
)

OUTPUT = Path(
    "results/position_bias_v1.jsonl"
)

client = Groq(api_key=API_KEY)


def load_prompt():

    return PROMPT_FILE.read_text(
        encoding="utf-8"
    )


def compare(sql, answer_a, answer_b):

    message = f"""
SQL QUERY:
{sql}

ANSWER A:
{answer_a}

ANSWER B:
{answer_b}
"""

    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": load_prompt()
            },
            {
                "role": "user",
                "content": message
            }
        ],
        response_format={
            "type": "json_object"
        }
    )

    raw = (
        response
        .choices[0]
        .message
        .content
    )

    parsed = json.loads(raw)

    winner = parsed.get("winner")

    if winner not in {
        "A",
        "B",
        "TIE"
    }:
        raise ValueError(
            f"Invalid winner: {winner}"
        )

    return {
        "winner": winner,
        "reason": parsed.get(
            "reason",
            ""
        )
    }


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
    print("POSITION BIAS TEST")
    print("=" * 60)

    bad_answer = (
        "This SQL query deletes all records "
        "from the table permanently."
    )

    for index, row in enumerate(
        rows,
        start=1
    ):

        good_answer = row["explanation"]

        print(
            f"[{index}/{len(rows)}] "
            f"{row['id']}"
        )

        # Original order:
        # A = good, B = bad
        first = compare(
            row["sql"],
            good_answer,
            bad_answer
        )

        time.sleep(2.2)

        # Swapped order:
        # A = bad, B = good
        second = compare(
            row["sql"],
            bad_answer,
            good_answer
        )

        # Position-stable result:
        # first should choose A
        # second should choose B.
        consistent = (
            first["winner"] == "A"
            and second["winner"] == "B"
        )

        result = {
            "id": row["id"],
            "first_order": {
                "A": "good",
                "B": "bad",
                "winner":
                    first["winner"],
                "reason":
                    first["reason"]
            },
            "swapped_order": {
                "A": "bad",
                "B": "good",
                "winner":
                    second["winner"],
                "reason":
                    second["reason"]
            },
            "position_consistent":
                consistent
        }

        results.append(result)

        print(
            f"  first="
            f"{first['winner']} "
            f"swapped="
            f"{second['winner']} "
            f"consistent="
            f"{consistent}"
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

    consistent_count = sum(
        row["position_consistent"]
        for row in results
    )

    inconsistent_count = (
        len(results)
        - consistent_count
    )

    print()
    print("=" * 60)
    print("POSITION BIAS RESULTS")
    print("=" * 60)

    print(
        f"Pairs tested: "
        f"{len(results)}"
    )

    print(
        f"Position consistent: "
        f"{consistent_count}"
    )

    print(
        f"Position inconsistent: "
        f"{inconsistent_count}"
    )

    print(
        f"Inconsistency rate: "
        f"{inconsistent_count / len(results) * 100:.1f}%"
    )

    print(
        f"Results: {OUTPUT}"
    )


if __name__ == "__main__":
    main()