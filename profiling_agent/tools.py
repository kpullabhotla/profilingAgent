from profiling_agent.db import execute_query


def list_tables(catalog: str, schema: str) -> list[str]:
    rows = execute_query(f"SHOW TABLES IN {catalog}.{schema}")
    return [r.get("tableName") or r.get("table_name", "") for r in rows]


def inspect_schema(catalog: str, schema: str, table: str) -> list[dict]:
    rows = execute_query(f"DESCRIBE TABLE {catalog}.{schema}.{table}")
    return [
        {"column": r["col_name"], "type": r["data_type"], "comment": r.get("comment", "")}
        for r in rows
        if r.get("col_name") and not r["col_name"].startswith("#")
    ]


def run_sql(query: str) -> list[dict]:
    try:
        return execute_query(query)
    except Exception as e:
        return [{"error": str(e)}]


def get_row_count(catalog: str, schema: str, table: str) -> dict:
    fqn = f"{catalog}.{schema}.{table}"
    return execute_query(f"SELECT COUNT(*) AS row_count FROM {fqn}")[0]


def profile_column(catalog: str, schema: str, table: str, column: str) -> dict:
    fqn = f"{catalog}.{schema}.{table}"

    base = execute_query(f"""
        SELECT
            COUNT(*)                                              AS total_rows,
            COUNT({column})                                       AS non_null_count,
            COUNT(*) - COUNT({column})                           AS null_count,
            ROUND((COUNT(*) - COUNT({column})) * 100.0
                  / NULLIF(COUNT(*), 0), 2)                      AS null_pct,
            COUNT(DISTINCT {column})                             AS distinct_count
        FROM {fqn}
    """)[0]

    # Numeric stats — silently skipped for non-numeric columns
    try:
        num = execute_query(f"""
            SELECT
                MIN(CAST({column} AS DOUBLE))  AS min_val,
                MAX(CAST({column} AS DOUBLE))  AS max_val,
                ROUND(AVG(CAST({column} AS DOUBLE)), 4) AS avg_val
            FROM {fqn}
            WHERE {column} IS NOT NULL
        """)[0]
        base.update(num)
    except Exception:
        pass

    return base


def detect_duplicates(catalog: str, schema: str, table: str, key_columns: list[str]) -> list[dict]:
    fqn  = f"{catalog}.{schema}.{table}"
    keys = ", ".join(key_columns)
    return execute_query(f"""
        SELECT {keys}, COUNT(*) AS occurrences
        FROM {fqn}
        GROUP BY {keys}
        HAVING COUNT(*) > 1
        ORDER BY occurrences DESC
        LIMIT 50
    """)


def check_value_distribution(catalog: str, schema: str, table: str, column: str) -> list[dict]:
    fqn = f"{catalog}.{schema}.{table}"
    return execute_query(f"""
        SELECT
            {column}              AS value,
            COUNT(*)              AS row_count,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct
        FROM {fqn}
        GROUP BY {column}
        ORDER BY row_count DESC
        LIMIT 20
    """)
