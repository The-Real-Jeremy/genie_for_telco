# Databricks notebook source
# MAGIC %md
# MAGIC # Module 4 — Dashboards prompt index
# MAGIC See `guides/04-dashboards.md`.

# COMMAND ----------

prompts = {
    "scaffold": """
Build a telco operations dashboard against
main.jeremy_herbert_telco_workshop. Use raw_subscribers, raw_bills,
raw_network_incidents, raw_cell_sites, raw_usage_events.

Include:
1. KPI tiles: total subscribers, total monthly revenue (AUD),
   P1 incidents in last 30 days, avg congestion_index.
2. Line: monthly revenue trend by plan_family.
3. Bar: subscribers by state, coloured by segment.
4. Pie: subscriber count by plan_family.
5. Stacked bar: network incidents by cause and severity.
Filters: date, state, segment.
""",
    "pricing_buckets": """
Add a calculated dimension on raw_subscribers that buckets
monthly_price_aud into "budget" (<35), "standard" (35–80),
"premium" (>80). Use it as a colour encoding on the revenue bar chart.
""",
    "rolling_avg": """
Add a 7-day rolling average to the daily data_mb time series and a
percent-of-total contribution per state.
""",
    "polish_widgets": """
Add a gauge for average congestion_index by state, a big-number KPI
for total terabytes consumed this month, and a heatmap of incident
counts by cause × state.
""",
    "conditional_fmt": """
Colour congestion_index cells on the cell-site table: red >80, amber
60–80, green <60.
""",
    "cross_filter": """
Enable cross-filtering so clicking a state in the bar chart filters
every other widget. Add drill-through from a state in the bar chart
to a detail page for that state.
""",
    "what_if": """
Add a what-if page. Let the user enter a percentage uplift on
monthly_price_aud and show projected revenue vs current.
""",
    "sustainability": """
Add a sustainability page: total subscribers on 5G-capable plans,
fleet-wide average congestion_index, fraction of subscribers on
paperless billing.
""",
    "incidents_map": """
Add a map page. Plot raw_network_incidents using lat/lon. Colour by
severity (P1=red, P4=green). Size by affected_subscribers.
""",
    "subscriber_density": """
Add a subscriber-density map using raw_subscribers lat/lon. Use a hex-
bin or heatmap layer. Filter by segment.
""",
    "cell_overlay": """
Add a page with raw_cell_sites (coloured by technology) overlaid with
raw_network_incidents (coloured by cause). Filters: state and technology.
""",
    "publishing": """
Walk me through publishing options for this dashboard. Difference
between draft and published.
""",
    "break_fix": """
The monthly revenue widget is broken. Diagnose and fix it.
""",
}

for name, body in prompts.items():
    print(f"--- {name} ---")
    print(body)
