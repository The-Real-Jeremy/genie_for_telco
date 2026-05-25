# Databricks notebook source
# MAGIC %md
# MAGIC # Module 4B — Debugging prompts
# MAGIC See `guides/04b-debugging.md`.

# COMMAND ----------

prompts = {
    "cascade_trace": """
Cell 4 just failed. Trace the column name back to where it was
introduced and propose a fix.
""",
    "slow_scan": """
This aggregation is far too slow. Suggest at least two optimisations
and apply them.
""",
    "missing_prophet": """
Fix the missing prophet import — install it for me.
""",
    "wrong_churn_threshold": """
The churn flagging looks obviously wrong — almost everyone is flagged.
Diagnose and fix.
""",
    "sql_fix": """
Fix this SQL — it has errors.
""",
    "sql_partition_filter": """
This scan is slow. Propose a partition-friendly version that limits
to the last 30 days only.
""",
    "query_profile": """
Explain the slow stage in this profile and tell me what would speed
it up.
""",
    "pipeline_failure": """
Read the pipeline event log and the failing transformation file.
Explain what failed and propose a minimal fix.
""",
}

for name, body in prompts.items():
    print(f"--- {name} ---")
    print(body)
