# OpenAI function-calling tool schemas.
# Each entry maps directly to a function in tools.py.

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "list_tables",
            "description": "List all tables available in a Unity Catalog schema.",
            "parameters": {
                "type": "object",
                "properties": {
                    "catalog": {"type": "string", "description": "Unity Catalog name (e.g. 'main')"},
                    "schema":  {"type": "string", "description": "Schema name (e.g. 'default')"},
                },
                "required": ["catalog", "schema"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "inspect_schema",
            "description": "Get column names, data types, and comments for a Unity Catalog table.",
            "parameters": {
                "type": "object",
                "properties": {
                    "catalog": {"type": "string"},
                    "schema":  {"type": "string"},
                    "table":   {"type": "string"},
                },
                "required": ["catalog", "schema", "table"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_sql",
            "description": (
                "Execute any SQL query against Databricks and return the results as a list of rows. "
                "Use this for custom investigations, filtering, aggregations, or cross-table joins."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Valid Databricks SQL query"},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_row_count",
            "description": "Return the total number of rows in a table.",
            "parameters": {
                "type": "object",
                "properties": {
                    "catalog": {"type": "string"},
                    "schema":  {"type": "string"},
                    "table":   {"type": "string"},
                },
                "required": ["catalog", "schema", "table"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "profile_column",
            "description": (
                "Profile a single column: total rows, null count, null percentage, distinct count. "
                "For numeric columns also returns min, max, and average."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "catalog": {"type": "string"},
                    "schema":  {"type": "string"},
                    "table":   {"type": "string"},
                    "column":  {"type": "string", "description": "Column name to profile"},
                },
                "required": ["catalog", "schema", "table", "column"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "detect_duplicates",
            "description": (
                "Find rows that share the same values on a set of key columns. "
                "Use this to check uniqueness constraints or detect duplicated records."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "catalog":     {"type": "string"},
                    "schema":      {"type": "string"},
                    "table":       {"type": "string"},
                    "key_columns": {
                        "type":  "array",
                        "items": {"type": "string"},
                        "description": "Columns that together should be unique (e.g. ['order_id'])",
                    },
                },
                "required": ["catalog", "schema", "table", "key_columns"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_value_distribution",
            "description": (
                "Return the top 20 most frequent values in a column with their counts and percentages. "
                "Useful for spotting invalid categories, unexpected values, or skewed distributions."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "catalog": {"type": "string"},
                    "schema":  {"type": "string"},
                    "table":   {"type": "string"},
                    "column":  {"type": "string"},
                },
                "required": ["catalog", "schema", "table", "column"],
            },
        },
    },
]
