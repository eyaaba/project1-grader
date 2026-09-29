"""CS496 Project 1 demo dashboard. Run: streamlit run dashboard.py"""
from pathlib import Path
import json
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="The Grader | Project 1", page_icon="🧪", layout="wide")
st.title("The Grader")
st.caption("CS496 AI Engineering · SQL explanation evaluation · Saved results only (no API calls)")

@st.cache_data
def load_jsonl(relative_path):
    path = ROOT / relative_path
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return rows

def get_nested(row, *paths):
    for path in paths:
        obj = row
        for key in path.split("."):
            if isinstance(obj, dict):
                obj = obj.get(key)
            else:
                obj = None
        if obj is not None and obj != "":
            return obj
    return None

summary, prompts, human, browser, demo = st.tabs([
    "Overview", "Prompt comparison", "Human & judge", "Explore results", "Demo challenge"
])

with summary:
    st.subheader("Final held-out TEST")
    a, b, c, d = st.columns(4)
    a.metric("System calls", "120 / 120")
    b.metric("Judge calls", "120 / 120")
    c.metric("Judge-rated GOOD", "120 / 120")
    d.metric("Dropped items", "0")
    st.info("120/120 GOOD is the judge's rating, not a claim of 100% accuracy.")
    st.subheader("Latency")
    st.dataframe(pd.DataFrame([
        {"Component": "System", "Median (ms)": 2349.36, "p95 (ms)": 2582.98},
        {"Component": "Judge", "Median (ms)": 645.85, "p95 (ms)": 1303.54},
    ]), hide_index=True, use_container_width=True)
    st.subheader("Modeled cost")
    st.dataframe(pd.DataFrame([
        {"Component": "System", "Per 1,000 items ($)": .0474},
        {"Component": "Judge", "Per 1,000 items ($)": .1614},
        {"Component": "Full pipeline", "Per 1,000 items ($)": .2088},
    ]), hide_index=True, use_container_width=True)
    st.caption("At 100× traffic (100,000 items): approximately $20.88 in modeled API costs.")

with prompts:
    st.subheader("DEV prompt experiments")
    data = pd.DataFrame([
        {"Version": "V1 (selected)", "GOOD": 40, "Total": 40, "Input tokens": 8495, "Output tokens": 4210, "Median latency (ms)": 421.75, "p95 (ms)": 2524.52},
        {"Version": "V2", "GOOD": 40, "Total": 40, "Input tokens": 11375, "Output tokens": 4842, "Median latency (ms)": 449.55, "p95 (ms)": 3540.84},
    ])
    st.dataframe(data, hide_index=True, use_container_width=True)
    st.bar_chart(data.set_index("Version")[["Input tokens", "Output tokens"]])
    st.success("V1 was selected: the same observed DEV judge grades with fewer tokens and lower latency.")
    for name in ["system_v1.txt", "system_v2.txt", "CHANGELOG.md"]:
        path = ROOT / "prompts" / name
        with st.expander(name):
            st.code(path.read_text(encoding="utf-8") if path.exists() else "File not found in prompts/", language="text")

with human:
    st.subheader("Human annotation and judge reliability")
    a, b, c = st.columns(3)
    a.metric("Human–human agreement", "158 / 160", "98.8%")
    b.metric("Judge–human agreement", "158 / 160", "98.8%")
    c.metric("Controlled judge diagnostic", "29 / 30", "96.7%")
    st.warning("Cohen's κ = 0.0000 in both production comparisons because one annotator and the judge assigned GOOD to every item. Report raw agreement alongside κ.")
    st.dataframe(pd.DataFrame([
        {"Label": "GOOD", "Resolved humans": 158, "Judge": 160},
        {"Label": "PARTIAL", "Resolved humans": 2, "Judge": 0},
        {"Label": "BAD", "Resolved humans": 0, "Judge": 0},
    ]), hide_index=True, use_container_width=True)
    st.write("**Bias diagnostics:** position swaps: 0/10 inconsistencies; verbosity padding: 0/10 grade changes. Small samples do not prove the absence of bias.")
    st.subheader("Two documented judge misses")
    st.write("**sql_100:** An explanation introduced ‘dollars’ although the query specified no currency. Humans: PARTIAL; judge: GOOD.")
    st.write("**sql_120:** An explanation introduced ‘status codes’ although the query specified only status values. Humans: PARTIAL; judge: GOOD.")

with browser:
    st.subheader("Inspect saved evaluation results")
    choices = {
        "V1 DEV — system": "results/groq_system_v1_dev.jsonl",
        "V2 DEV — system": "results/groq_system_v2_dev.jsonl",
        "V1 TEST — system": "results/groq_system_v1_test.jsonl",
        "V1 DEV — judge": "results/judge_v1_system_v1_dev.jsonl",
        "V1 TEST — judge": "results/judge_v1_system_v1_test.jsonl",
        "Resolved human labels": "data/golden_labeled.jsonl",
    }
    selected = st.selectbox("Dataset", list(choices))
    rows = load_jsonl(choices[selected])
    if not rows:
        st.warning(f"No records found at {choices[selected]}. Put dashboard.py in your repository root.")
    else:
        st.caption(f"{len(rows)} saved records")
        query = st.text_input("Filter by item ID or SQL text")
        if query:
            rows = [r for r in rows if query.lower() in json.dumps(r, ensure_ascii=False).lower()]
        st.dataframe(pd.json_normalize(rows), hide_index=True, use_container_width=True)
        if rows:
            ids = [str(get_nested(r, "id", "item_id", "input.id") or f"row {i+1}") for i, r in enumerate(rows)]
            index = st.selectbox("Inspect one item", range(len(rows)), format_func=lambda i: ids[i])
            st.json(rows[index], expanded=True)

with demo:
    st.subheader("Challenge the judge (offline demonstration)")
    st.write("**SQL:** `SELECT name, price FROM products WHERE price <= 50;`")
    st.write("**Explanation:** ‘This query retrieves the names and prices of all products that cost fifty dollars or less.’")
    if st.button("Reveal evaluation"):
        st.error("Resolved humans: PARTIAL — currency is not specified by the SQL.")
        st.warning("Recorded judge: GOOD — it missed this unsupported assumption.")
    st.caption("This replays a documented failure; it does not call a model or claim a new live judgment.")
