---
name: pipeline-scaffolder
description: Scaffold a Lakeflow declarative pipeline against the telco tables. Triggers on scaffold a pipeline, build a medallion pipeline, create a Lakeflow pipeline.
triggers:
  - scaffold a pipeline
  - build a medallion pipeline
  - create a Lakeflow pipeline
---

# pipeline-scaffolder — Lakeflow scaffold over the telco tables

Use this when the user wants a fresh medallion pipeline.

## Defaults

* **Schema:** `main.jeremy_herbert_telco_workshop`
* **Naming:** `bronze_*`, `silver_*`, `gold_*`
* **Compute:** serverless

## Cleaning rules to bake into silver

| Table | Rule |
|---|---|
| `silver_usage_events` | drop rows where `data_mb` is null or < 0 |
| `silver_bills` | dedup on `bill_id` |
| `silver_network_incidents` | drop rows where `started_at > current_timestamp()` |
| All silver | cast `*_date` columns to DATE, `*_at` to TIMESTAMP |

## Suggested gold tables

* `gold_subscriber_usage_daily`
* `gold_network_reliability_daily`
* `gold_revenue_monthly`
* `gold_cell_site_risk`

## Output

Produce a folder with one transformation file per layer per table.
Include `EXPECT` clauses (DLT expectations) that drop violating rows.
Show the file tree before generating any code.
