# Databricks Notebook — Data Profiling Agent
# ─────────────────────────────────────────────────────────────────────────────
# Copy each cell block into a separate notebook cell.
# Run cells top-to-bottom on first use; re-run Cell 4 onward for subsequent runs.
# ─────────────────────────────────────────────────────────────────────────────

# ── Cell 1: Install dependencies ─────────────────────────────────────────────
# %pip install openai databricks-sql-connector python-dotenv
# dbutils.library.restartPython()


# ── Cell 2: Set credentials ───────────────────────────────────────────────────
# Replace values below, or set them as Databricks Secrets and use
# dbutils.secrets.get(scope="...", key="...") instead of plain strings.

import os, sys

os.environ["DATABRICKS_HOST"]      = "<workspace>.azuredatabricks.net"   # no https://
os.environ["DATABRICKS_HTTP_PATH"] = "/sql/1.0/warehouses/<warehouse-id>"
os.environ["DATABRICKS_TOKEN"]     = "<databricks-personal-access-token>"
os.environ["OPENAI_API_KEY"]       = "<openai-api-key>"
os.environ["OPENAI_MODEL"]         = "gpt-4o"                            # or gpt-4o-mini

# Make the package importable when running from the repo root in a notebook
repo_root = "/Workspace/Repos/<your-user>/multiAgentWorkflow"  # adjust to your Repos path
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)


# ── Cell 3: Create sample Unity Catalog data ─────────────────────────────────
# Skip this cell if you want to profile your own existing tables.

from profiling_agent.sample_data import setup_sample_data

CATALOG = "main"          # change to your catalog
SCHEMA  = "profiling_demo"

setup_sample_data(catalog=CATALOG, schema=SCHEMA)


# ── Cell 4: Run the agent — single table ─────────────────────────────────────

from profiling_agent.agent import run_agent

report = run_agent(
    f"Profile the orders table in {CATALOG}.{SCHEMA}. "
    "Identify all data quality issues including nulls, invalid values, "
    "duplicates, and out-of-range amounts. Produce a structured report."
)


# ── Cell 5: Run the agent — multiple tables ───────────────────────────────────
# Uncomment to profile all tables in the schema and concatenate reports.

# from profiling_agent.tools import list_tables
# from profiling_agent.agent import run_agent

# tables  = list_tables(catalog=CATALOG, schema=SCHEMA)
# reports = {}

# for table in tables:
#     print(f"\n{'═' * 60}")
#     print(f"Profiling: {CATALOG}.{SCHEMA}.{table}")
#     print(f"{'═' * 60}")
#     reports[table] = run_agent(
#         f"Profile {CATALOG}.{SCHEMA}.{table}. "
#         "Report all data quality issues found."
#     )

# print("\nAll tables profiled:", list(reports.keys()))


# ── Cell 6: Run the agent on your own table ───────────────────────────────────
# Replace with your actual catalog, schema, and table names.

# report = run_agent(
#     "Profile catalog.schema.your_table. "
#     "Focus on null rates, duplicate keys, and any values outside expected ranges."
# )
