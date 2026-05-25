# Databricks notebook source
# MAGIC %md
# MAGIC # Module 2 — Lakeflow prompt index
# MAGIC
# MAGIC The full module is in `guides/02-data-engineering.md`. This notebook
# MAGIC just collects the prompts in one place so you can paste them quickly
# MAGIC during a live workshop.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Bronze → silver → gold scaffold

# COMMAND ----------

prompts = {}

prompts["scaffold"] = """
Build a medallion pipeline over main.jeremy_herbert_telco_workshop.
Source tables: raw_subscribers, raw_usage_events, raw_bills,
raw_network_incidents, raw_weather, raw_cell_sites, raw_promotions.

Bronze: pass-through with schema enforcement.
Silver: clean nulls and negatives on data_mb; dedup bills on bill_id;
drop future-dated network incidents.
Gold:
  1. gold_subscriber_usage_daily — daily voice/sms/data per subscriber
     joined to plan_family.
  2. gold_network_reliability_daily — incidents and weather per state
     per day, plus average congestion_index.
  3. gold_revenue_monthly — monthly revenue per state and plan_family
     plus delinquency rate.
"""

prompts["expectations"] = """
Add data-quality expectations:
  silver_usage_events: data_mb IS NOT NULL AND data_mb >= 0
  silver_bills: count over bill_id should be 1
  silver_network_incidents: started_at <= current_timestamp()
Make violations drop the row, not fail the pipeline.
"""

prompts["break_silver_bills"] = """
In silver_bills, replace amount_due_aud with billing_total_aud (a column
that does not exist). Save the change but don't run it yet.
"""

prompts["fix_pipeline"] = """
The pipeline just failed. Read the event log and the offending file,
explain what's wrong, then propose a fix.
"""

prompts["explain_pipeline"] = """
Explain every step of this pipeline as if you were briefing a new
joiner. Cover lineage from raw to gold, the cleaning rules, what each
gold table is for, and any assumptions you had to make.
"""

prompts["new_gold_cell_risk"] = """
Add a gold table gold_cell_site_risk. For each cell site, calculate:
  - twelve_month_failures (from raw_cell_sites)
  - congestion_index (from raw_cell_sites)
  - age_years (today - install_date)
  - nearby_incidents_30d: count of silver_network_incidents in the same
    state in the last 30 days
  - risk_score: weighted combination (50% congestion_index, 30% age,
    20% nearby_incidents_30d), scaled to 0–100.
Carry through latitude/longitude.
"""

for name, body in prompts.items():
    print(f"--- {name} ---")
    print(body)
