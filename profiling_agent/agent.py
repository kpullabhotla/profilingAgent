import json
from openai import OpenAI
from profiling_agent.config import OPENAI_API_KEY, OPENAI_MODEL
import profiling_agent.tools as tool_fns
from profiling_agent.schemas import TOOL_SCHEMAS

client = OpenAI(api_key=OPENAI_API_KEY)

SYSTEM_PROMPT = """You are a data engineering profiling agent connected to Databricks Unity Catalog.
Your job is to thoroughly investigate tables for data quality issues.

When profiling a table, follow this sequence:
1. Inspect the schema — understand every column name and type.
2. Get the row count.
3. Profile every column — check nulls, distinct count, and for numerics: min, max, avg.
4. Check value distributions on string/categorical columns to spot invalid or unexpected values.
5. Detect duplicates on likely primary key columns (columns named *_id or similar).
6. Run targeted SQL for any anomaly that needs deeper investigation.
7. Produce a structured final report with:
   - Table summary (row count, column count)
   - Per-column findings (nulls, distinct count, value range, anomalies)
   - Duplicate findings
   - Recommendations for each issue found

Be thorough. If a finding looks suspicious, dig deeper before concluding."""

TOOL_DISPATCH = {
    "list_tables":            lambda a: tool_fns.list_tables(a["catalog"], a["schema"]),
    "inspect_schema":         lambda a: tool_fns.inspect_schema(a["catalog"], a["schema"], a["table"]),
    "run_sql":                lambda a: tool_fns.run_sql(a["query"]),
    "get_row_count":          lambda a: tool_fns.get_row_count(a["catalog"], a["schema"], a["table"]),
    "profile_column":         lambda a: tool_fns.profile_column(a["catalog"], a["schema"], a["table"], a["column"]),
    "detect_duplicates":      lambda a: tool_fns.detect_duplicates(a["catalog"], a["schema"], a["table"], a["key_columns"]),
    "check_value_distribution": lambda a: tool_fns.check_value_distribution(a["catalog"], a["schema"], a["table"], a["column"]),
}


def run_agent(goal: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user",   "content": goal},
    ]

    print(f"\n{'═' * 60}")
    print(f"Goal: {goal}")
    print(f"{'═' * 60}\n")

    step = 0
    while True:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            tools=TOOL_SCHEMAS,
            tool_choice="auto",
        )

        choice  = response.choices[0]
        message = choice.message

        # Append assistant turn (preserve tool_calls field for OpenAI multi-turn)
        messages.append(message)

        # Agent finished — print report and return
        if choice.finish_reason == "stop":
            report = message.content or ""
            print(f"\n{'─' * 60}")
            print("Agent Report:")
            print(f"{'─' * 60}")
            print(report)
            return report

        # Execute tool calls and feed results back
        if choice.finish_reason == "tool_calls":
            step += 1
            tool_results = []

            for tool_call in message.tool_calls:
                name = tool_call.function.name
                args = json.loads(tool_call.function.arguments)

                print(f"[Step {step}] → {name}({json.dumps(args)})")

                result = TOOL_DISPATCH[name](args)

                preview = json.dumps(result, default=str)
                print(f"          ← {preview[:140]}{'...' if len(preview) > 140 else ''}\n")

                tool_results.append({
                    "role":         "tool",
                    "tool_call_id": tool_call.id,
                    "content":      json.dumps(result, default=str),
                })

            messages.extend(tool_results)
