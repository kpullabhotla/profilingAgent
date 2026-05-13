import os
from dotenv import load_dotenv

load_dotenv()

# Required — your Databricks workspace hostname (no https://)
# e.g. adb-1234567890.12.azuredatabricks.net
DATABRICKS_HOST      = os.environ["DATABRICKS_HOST"]

# Required — SQL warehouse HTTP path
# e.g. /sql/1.0/warehouses/abc123def456
DATABRICKS_HTTP_PATH = os.environ["DATABRICKS_HTTP_PATH"]

# Optional — leave unset to authenticate via Databricks CLI (your own identity)
# Set this only if you want to use a PAT or a specific token explicitly.
# DATABRICKS_TOKEN = os.environ.get("DATABRICKS_TOKEN")

# OpenAI
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
OPENAI_MODEL   = os.getenv("OPENAI_MODEL", "gpt-4o")

# Default Unity Catalog target (overridden per run)
DEFAULT_CATALOG = os.getenv("TARGET_CATALOG", "main")
DEFAULT_SCHEMA  = os.getenv("TARGET_SCHEMA",  "default")
