"""
Databricks SQL connection with unified authentication.

Auth is resolved in this order (first match wins):
  1. DATABRICKS_TOKEN env var        — explicit PAT or OAuth token
  2. Databricks CLI config           — after `databricks auth login`
  3. Azure DefaultAzureCredential    — MSI, az login, workload identity, etc.
     (only attempted when DATABRICKS_AUTH_TYPE=azure-client-secret or on Azure)

Set only DATABRICKS_HOST; leave DATABRICKS_TOKEN unset to use CLI/OAuth identity.
"""

import os
from databricks import sql
from databricks.sdk import WorkspaceClient

_connection = None


def _resolve_token() -> str:
    """Return a short-lived OAuth token for the current user identity."""
    explicit_token = os.getenv("DATABRICKS_TOKEN")
    if explicit_token:
        return explicit_token

    # databricks-sdk resolves credentials from CLI config, env vars,
    # Azure MSI, or any other configured credential provider automatically.
    host = os.environ["DATABRICKS_HOST"]
    w    = WorkspaceClient(host=f"https://{host}" if not host.startswith("https") else host)
    return w.config.authenticate()["Authorization"].removeprefix("Bearer ")


def get_connection():
    global _connection
    if _connection is None:
        host       = os.environ["DATABRICKS_HOST"]
        http_path  = os.environ["DATABRICKS_HTTP_PATH"]
        token      = _resolve_token()

        _connection = sql.connect(
            server_hostname=host,
            http_path=http_path,
            access_token=token,
        )
    return _connection


def execute_query(query: str) -> list[dict]:
    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute(query)
        if cursor.description is None:
            return []
        columns = [d[0] for d in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def close_connection():
    global _connection
    if _connection is not None:
        _connection.close()
        _connection = None
