# Databricks notebook source
# MAGIC %md
# MAGIC # Telco data explorer — with three planted bugs
# MAGIC
# MAGIC This notebook is the canvas for Module 1. It contains three deliberate
# MAGIC mistakes you'll fix with Genie Code's `/fix` command and chat.
# MAGIC
# MAGIC | Cell             | Bug?        | What you should learn                                  |
# MAGIC | ---------------- | ----------- | ------------------------------------------------------ |
# MAGIC | Subscribers preview | none      | Read a table and display it.                           |
# MAGIC | Bug 1            | wrong column | `/fix` on a runtime AnalysisException.                |
# MAGIC | Bug 2            | missing import | `/fix` on a NameError, which adds an import.        |
# MAGIC | Bug 3            | wrong join   | Semantic bug — runs but returns empty. Describe it.   |
# MAGIC | Visualisation    | none        | Confirm a clean run after the fixes.                  |
# MAGIC
# MAGIC The catalog / schema is set once at the top of the notebook. If you
# MAGIC renamed `SCHEMA` in the generator, change it here too.

# COMMAND ----------

CATALOG = "main"
SCHEMA = "jeremy_herbert_telco_workshop"
spark.sql(f"USE CATALOG {CATALOG}")
spark.sql(f"USE SCHEMA {SCHEMA}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Subscribers preview
# MAGIC No bug. This cell exists so you have something to point `/explain` at.

# COMMAND ----------

subscribers_df = spark.table(f"{CATALOG}.{SCHEMA}.raw_subscribers")
subscribers_df.display()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Bug 1 — wrong column name
# MAGIC
# MAGIC This cell should compute the average hourly `data_mb` per network type.
# MAGIC It references a column that does *not* exist on `raw_usage_events`.
# MAGIC Run the cell, then use `/fix` on the error.

# COMMAND ----------

usage_df = spark.table(f"{CATALOG}.{SCHEMA}.raw_usage_events")
(
    usage_df
    .groupBy("network_type")
    .agg({"data_used_mb": "avg"})         # ← BUG: the column is data_mb
    .display()
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Bug 2 — missing import
# MAGIC
# MAGIC This cell looks fine, but `F` has not been imported yet. Run it, get a
# MAGIC `NameError`, then ask Genie Code to fix it. The expected fix is to add
# MAGIC `from pyspark.sql import functions as F` at the top of the cell.

# COMMAND ----------

heavy_users_df = (
    usage_df
    .filter(F.col("data_mb") > 50)        # ← BUG: F not imported
    .groupBy("subscriber_id")
    .count()
    .orderBy(F.col("count").desc())
    .limit(20)
)
heavy_users_df.display()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Bug 3 — wrong join key (semantic)
# MAGIC
# MAGIC This cell joins subscribers and bills, but on the wrong columns. It will
# MAGIC run successfully and produce **zero rows** — the worst kind of bug, the
# MAGIC one that doesn't error.
# MAGIC
# MAGIC The correct join is `subscribers.subscriber_id = bills.subscriber_id`.
# MAGIC The cell currently joins `subscribers.full_name` to `bills.subscriber_id`,
# MAGIC which never matches.
# MAGIC
# MAGIC Describe the problem to Genie Code in words.

# COMMAND ----------

bills_df = spark.table(f"{CATALOG}.{SCHEMA}.raw_bills")

revenue_by_segment_df = (
    subscribers_df.alias("s")
    .join(
        bills_df.alias("b"),
        on=subscribers_df.full_name == bills_df.subscriber_id,    # ← BUG
        how="inner",
    )
    .groupBy("s.segment")
    .agg({"b.amount_due_aud": "sum"})
)
revenue_by_segment_df.display()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Final cell — should work after fixes
# MAGIC
# MAGIC Once all three bugs are fixed, this cell renders a small bar chart of
# MAGIC average bill amount by `plan_family`. If the chart renders with sensible
# MAGIC values (postpaid > business > prepaid roughly), the upstream cells are
# MAGIC clean.

# COMMAND ----------

import pyspark.sql.functions as F  # local import keeps this cell independent

plan_summary_df = (
    bills_df
    .join(subscribers_df.select("subscriber_id", "plan_family"), on="subscriber_id", how="inner")
    .groupBy("plan_family")
    .agg(F.round(F.avg("amount_due_aud"), 2).alias("avg_bill_aud"))
    .orderBy(F.col("avg_bill_aud").desc())
)
plan_summary_df.display()
