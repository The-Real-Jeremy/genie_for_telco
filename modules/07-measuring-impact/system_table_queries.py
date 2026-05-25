# Databricks notebook source
# MAGIC %md
# MAGIC # Genie Code adoption — system table queries
# MAGIC
# MAGIC Run these in order. Each one is independent. The current table is
# MAGIC `system.access.assistant_events`; if your workspace exposes a
# MAGIC differently-named one, the column names you need (`event_time`,
# MAGIC `initiated_by`, `workspace_id`) are stable.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Q1 — Interactions last week

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT COUNT(*) AS interactions_last_week
# MAGIC FROM   system.access.assistant_events
# MAGIC WHERE  event_time >= current_timestamp() - INTERVAL 7 DAY;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Q2 — Top 10 users (last 30 days)

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT initiated_by,
# MAGIC        COUNT(*) AS interactions
# MAGIC FROM   system.access.assistant_events
# MAGIC WHERE  event_time >= current_timestamp() - INTERVAL 30 DAY
# MAGIC GROUP BY initiated_by
# MAGIC ORDER BY interactions DESC
# MAGIC LIMIT 10;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Q3 — Daily active users (last 30 days)

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT to_date(event_time) AS day,
# MAGIC        COUNT(DISTINCT initiated_by) AS dau
# MAGIC FROM   system.access.assistant_events
# MAGIC WHERE  event_time >= current_timestamp() - INTERVAL 30 DAY
# MAGIC GROUP BY to_date(event_time)
# MAGIC ORDER BY day;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Q4 — Interactions by workspace (last 30 days)

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT workspace_id,
# MAGIC        COUNT(*) AS interactions
# MAGIC FROM   system.access.assistant_events
# MAGIC WHERE  event_time >= current_timestamp() - INTERVAL 30 DAY
# MAGIC GROUP BY workspace_id
# MAGIC ORDER BY interactions DESC;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Q5 — Hour-of-day usage profile
# MAGIC Useful for sizing serverless capacity for AI features.

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT hour(event_time) AS hour_of_day,
# MAGIC        COUNT(*)         AS interactions
# MAGIC FROM   system.access.assistant_events
# MAGIC WHERE  event_time >= current_timestamp() - INTERVAL 14 DAY
# MAGIC GROUP BY hour(event_time)
# MAGIC ORDER BY hour_of_day;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Q6 — New vs returning users this week

# COMMAND ----------

# MAGIC %sql
# MAGIC WITH first_seen AS (
# MAGIC   SELECT initiated_by,
# MAGIC          MIN(event_time) AS first_event_at
# MAGIC   FROM   system.access.assistant_events
# MAGIC   GROUP BY initiated_by
# MAGIC ),
# MAGIC week AS (
# MAGIC   SELECT initiated_by
# MAGIC   FROM   system.access.assistant_events
# MAGIC   WHERE  event_time >= current_timestamp() - INTERVAL 7 DAY
# MAGIC )
# MAGIC SELECT
# MAGIC   COUNT(DISTINCT w.initiated_by) AS active_users_this_week,
# MAGIC   COUNT(DISTINCT CASE WHEN f.first_event_at >= current_timestamp() - INTERVAL 7 DAY THEN w.initiated_by END) AS new_users_this_week
# MAGIC FROM week w
# MAGIC LEFT JOIN first_seen f USING (initiated_by);
