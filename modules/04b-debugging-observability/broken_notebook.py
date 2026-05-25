# Databricks notebook source
# MAGIC %md
# MAGIC # Broken telco notebook — four debugging scenarios
# MAGIC
# MAGIC This notebook is intentionally broken in four different ways. Each one
# MAGIC corresponds to a section of `guides/04b-debugging.md`.
# MAGIC
# MAGIC | Cell range | Scenario              | What you'll practise               |
# MAGIC | ---------- | --------------------- | ---------------------------------- |
# MAGIC | 1–4        | Cascade rename        | Tracing an error back to its source |
# MAGIC | 5          | Slow full table scan  | `/optimize` plus partition filters |
# MAGIC | 6          | Missing prophet       | `/repairEnvironment` and pip install |
# MAGIC | 7          | Wrong churn threshold | Semantic bug — almost every subscriber flagged |

# COMMAND ----------

CATALOG = "main"
SCHEMA = "jeremy_herbert_telco_workshop"
spark.sql(f"USE CATALOG {CATALOG}")
spark.sql(f"USE SCHEMA {SCHEMA}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 1 — load (clean)

# COMMAND ----------

from pyspark.sql import functions as F

usage = spark.table(f"{CATALOG}.{SCHEMA}.raw_usage_events")
subscribers = spark.table(f"{CATALOG}.{SCHEMA}.raw_subscribers")
bills = spark.table(f"{CATALOG}.{SCHEMA}.raw_bills")

print(f"raw_usage_events: {usage.count():,} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 2 — early projection (clean)

# COMMAND ----------

usage_slim = usage.select("subscriber_id", "event_timestamp", "data_mb", "voice_minutes", "network_type")
usage_slim.printSchema()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 3 — innocent-looking rename
# MAGIC
# MAGIC We rename `subscriber_id` to `sub_id` here. The downstream cell still
# MAGIC expects `subscriber_id`. This is the **upstream source** of the bug.

# COMMAND ----------

usage_slim = usage_slim.withColumnRenamed("subscriber_id", "sub_id")
usage_slim.printSchema()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 4 — Scenario A: cascade rename failure
# MAGIC
# MAGIC This cell references `subscriber_id` and will fail with an
# MAGIC `AnalysisException`. Ask Genie Code to trace the error back.

# COMMAND ----------

top_users = (
    usage_slim
    .groupBy("subscriber_id")                                       # ← BUG (renamed in cell 3)
    .agg(F.sum("data_mb").alias("total_data_mb"))
    .orderBy(F.col("total_data_mb").desc())
    .limit(20)
)
top_users.display()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 5 — Scenario B: slow full-table scan
# MAGIC
# MAGIC This cell aggregates ~10M rows with no filter and no projection. Run
# MAGIC it, then ask `/optimize`. Expected suggestions: a date predicate, an
# MAGIC explicit projection, optionally a sample for exploration.

# COMMAND ----------

big = spark.table(f"{CATALOG}.{SCHEMA}.raw_usage_events")
result = (
    big.groupBy("network_type")
    .agg(
        F.avg("data_mb").alias("avg_data_mb"),
        F.avg("voice_minutes").alias("avg_voice_minutes"),
        F.sum("sms_count").alias("total_sms"),
    )
)
result.display()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 6 — Scenario C: missing package
# MAGIC
# MAGIC This cell imports `prophet`, which probably isn't installed. Use
# MAGIC `/repairEnvironment` or just ask "fix the missing prophet import" and
# MAGIC let Genie Code add the install + restart.

# COMMAND ----------

from prophet import Prophet  # ← will raise ModuleNotFoundError

monthly = (
    bills
    .groupBy("billing_period")
    .agg(F.sum("amount_due_aud").alias("revenue"))
    .toPandas()
    .rename(columns={"billing_period": "ds", "revenue": "y"})
)
monthly["ds"] = monthly["ds"] + "-01"
m = Prophet()
m.fit(monthly)
future = m.make_future_dataframe(periods=90)
forecast = m.predict(future)
print(forecast.tail())

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 7 — Scenario D: wrong churn threshold (semantic)
# MAGIC
# MAGIC This cell flags churn-risk subscribers. It currently uses
# MAGIC `monthly_price_aud` instead of `is_delinquent`, and the comparator is
# MAGIC inverted (`<` instead of `==`). The result: ~95% of subscribers are
# MAGIC flagged. Spot it from the count, then ask Genie Code to fix it.

# COMMAND ----------

churn_signal = bills.groupBy("subscriber_id").agg(F.max("is_delinquent").alias("ever_delinquent"))

flagged = (
    subscribers
    .join(churn_signal, on="subscriber_id", how="left")
    .withColumn(
        "is_churn_risk",
        F.col("monthly_price_aud") < 1000,                                  # ← BUG (wrong column + inverted)
    )
)

print(
    "Flagged %.1f%% of subscribers as churn-risk"
    % (flagged.filter("is_churn_risk").count() / subscribers.count() * 100)
)
flagged.select("subscriber_id", "plan_family", "monthly_price_aud", "is_churn_risk").show(20)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Final sanity check (should work after all four fixes)
# MAGIC
# MAGIC If everything is fixed, this cell renders a simple per-state revenue
# MAGIC summary.

# COMMAND ----------

(
    bills
    .join(subscribers.select("subscriber_id", "state"), on="subscriber_id", how="inner")
    .groupBy("state")
    .agg(F.round(F.sum("amount_due_aud"), 2).alias("total_revenue_aud"))
    .orderBy(F.col("total_revenue_aud").desc())
    .display()
)
