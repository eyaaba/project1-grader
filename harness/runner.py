import json
import os
import time

from dotenv import load_dotenv
from google import genai

from harness.schema import validate_system_output


# Load environment variables
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY was not found in .env")


# Create Gemini client
client = genai.Client(api_key=API_KEY)


def load_prompt():
    with open("prompts/system_v1.txt", "r", encoding="utf-8") as f:
        return f.read()


def run_system(sql_query):
    system_prompt = load_prompt()

    full_prompt = f"""
{system_prompt}

SQL query:
{sql_query}
"""

    start = time.perf_counter()

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=full_prompt,
        config={
            "temperature": 0,
            "response_mime_type": "application/json",
        },
    )

    latency_ms = (time.perf_counter() - start) * 1000

    raw_output = response.text

    try:
        parsed_output = json.loads(raw_output)
    except json.JSONDecodeError:
        return {
            "success": False,
            "output": None,
            "raw_output": raw_output,
            "latency_ms": round(latency_ms, 2),
            "error": "Invalid JSON",
        }

    if not validate_system_output(parsed_output):
        return {
            "success": False,
            "output": None,
            "raw_output": raw_output,
            "latency_ms": round(latency_ms, 2),
            "error": "Schema validation failed",
        }

    return {
        "success": True,
        "output": parsed_output,
        "raw_output": raw_output,
        "latency_ms": round(latency_ms, 2),
        "error": None,
    }


if __name__ == "__main__":

    test_sql = """
SELECT name, salary
FROM employees
WHERE salary > 3000
ORDER BY salary DESC;
"""

    result = run_system(test_sql)

    print(json.dumps(result, indent=2, ensure_ascii=False))