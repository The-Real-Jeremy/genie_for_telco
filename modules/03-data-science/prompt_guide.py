# Databricks notebook source
# MAGIC %md
# MAGIC # Module 3 — Data Science prompt index
# MAGIC See `guides/03-data-science.md` for the narrative.

# COMMAND ----------

prompts = {}

prompts["segmentation"] = """
Segment our subscribers using usage and billing behaviour. Use
main.jeremy_herbert_telco_workshop.raw_subscribers joined to
raw_bills (subscriber_id) and raw_usage_events (subscriber_id).

Engineer at least: avg monthly data_mb, peak-to-offpeak data ratio,
avg voice_minutes, overage frequency, delinquency rate, tenure
months, plan_family. Cluster into a small number of meaningful groups
and visualise cluster sizes and feature distributions inside each cluster.
"""

prompts["segmentation_named"] = """
Give each cluster a human-friendly name and a one-sentence description.
Which one should we target with a 5G upgrade offer, and why?
"""

prompts["forecast"] = """
Build a 14-day forecast of daily total data_mb per state. Source:
raw_usage_events aggregated daily, joined to raw_weather on (date, state).
Include temperature and is_heatwave as features.
"""

prompts["forecast_scenario"] = """
Hold everything else constant, but simulate a 5-degree-above-average
week. Re-forecast and tell me where capacity will be tightest.
"""

prompts["churn"] = """
Build a churn prediction model. Churn = contract_end_date within next
60 days AND at least one delinquent bill in the previous 6 months.

Features: tenure, plan_family, overage frequency, delinquency count,
avg daily data_mb, voice_minutes trend over the last 60 days, whether
the subscriber has been targeted by retention promotions, P1/P2
incident count in their state in the last 90 days.

Train a classifier, report ROC-AUC, feature importance, and the top
100 highest-risk subscribers.
"""

prompts["churn_segments_link"] = """
For each cluster from Part A, what's the average predicted churn
probability? Recommend one intervention per cluster.
"""

prompts["promo_effectiveness"] = """
Analyse raw_promotions joined to raw_subscribers and raw_bills. For
each promo_kind, compute: acceptance rate, average credit_aud paid,
change in average monthly bill amount in the 3 months after vs the 3
months before acceptance. Break it down by segment and plan_family.

Which combo of promo_kind and segment gives the best post-promotion
retention (proxied by lower delinquency)?
"""

for name, body in prompts.items():
    print(f"--- {name} ---")
    print(body)
