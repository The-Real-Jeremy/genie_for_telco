# Module 2 — Data Engineering with Lakeflow (≈ 60 min)

**Storyline.** Network ops needs a daily view of usage, cell-site
congestion, and recent incidents. Finance wants a clean revenue cut by
plan and state. Both are blocked on the raw landing tables — those
have nulls, duplicates, and an occasional future-dated row. Time to
build a proper bronze → silver → gold pipeline. The whole thing is
driven from Genie Code's Agent mode.

**Schema:** `main.jeremy_herbert_telco_workshop`.

## Data context

| Table | Approx rows | Notes |
|---|---|---|
| `raw_subscribers` | 50K | Join key is `subscriber_id`. |
| `raw_usage_events` | ~10.8M | Has ~2% null `data_mb` and ~0.1% negative — clean in silver. |
| `raw_bills` | ~603K | Has ~0.5% duplicate `bill_id` — dedup in silver. |
| `raw_network_incidents` | 5K | Has ~1% future-dated rows — filter in silver. |
| `raw_weather` | 2.9K | One row per (date, state). |
| `raw_cell_sites` | 2K | Has `latitude`/`longitude`. |
| `raw_promotions` | 20K | Join on `subscriber_id`. |

## 1. Open a Lakeflow pipeline (≈ 5 min)

1. **New → Pipeline → Lakeflow Declarative Pipeline.**
2. Name it **Optus Telco Pipeline**.
3. In the side panel, find the **Genie Code** section and switch to
   **Agent mode**.

## 2. Build the medallion (≈ 20 min)

In the pipeline editor, paste this as the first prompt to the agent:

```
Build a medallion pipeline over main.jeremy_herbert_telco_workshop.
Source tables: raw_subscribers, raw_usage_events, raw_bills,
raw_network_incidents, raw_weather, raw_cell_sites, raw_promotions.

Bronze: pass-through with schema enforcement.
Silver: handle these issues — null data_mb, negative data_mb,
duplicate bill_id, future-dated network incidents (started_at > now).
Cast types correctly. Join nothing here; just clean.
Gold: produce three tables.
  1. gold_subscriber_usage_daily — daily voice / sms / data per
     subscriber, joined to plan_family from raw_subscribers.
  2. gold_network_reliability_daily — incidents and weather per state
     per day, including average congestion_index from raw_cell_sites.
  3. gold_revenue_monthly — monthly revenue per state and plan_family,
     including delinquency rate.
```

What the agent should produce:

| Layer | Tables |
|---|---|
| Bronze | `bronze_subscribers`, `bronze_usage_events`, `bronze_bills`, `bronze_network_incidents`, `bronze_weather`, `bronze_cell_sites`, `bronze_promotions` |
| Silver | Same names with `silver_` prefix, with the cleaning rules above applied. |
| Gold | `gold_subscriber_usage_daily`, `gold_network_reliability_daily`, `gold_revenue_monthly` |

### 2.1 Review what it generated

Open each generated transformation file. Ask Agent:

```
Walk me through every silver transformation. For each, tell me which
data-quality rule it enforces and what the row-count delta is going
to look like in practice.
```

### 2.2 Add formal expectations

```
Add data-quality expectations to the silver layer:
  - silver_usage_events: data_mb IS NOT NULL AND data_mb >= 0
  - silver_bills: count over bill_id should be 1
  - silver_network_incidents: started_at <= current_timestamp()
Make expectation violations drop the row, not fail the whole pipeline.
```

### 2.3 Run it

Use the **Dry run** / validation mode in the pipeline UI first. Then a
full refresh. Watch the run UI — every layer should materialise.

## 3. Break it on purpose (≈ 10 min)

To get a feel for how Agent triages real failures, deliberately break
the silver bills transformation:

```
In silver_bills, replace the column reference amount_due_aud with
billing_total_aud, which does not exist in the source. Save the
change but don't run it yet.
```

Run the pipeline. It will fail with a column-resolution error.
Now ask the agent:

```
The pipeline just failed. Read the event log and the offending file,
explain what's wrong, then propose a fix.
```

The expected answer: the agent points at the wrong column name and
proposes reverting to `amount_due_aud`. Accept the change and re-run.

## 4. Explain the whole thing in words (≈ 5 min)

```
Explain every step of this pipeline as if you were briefing a new
joiner. Cover lineage from raw to gold, the cleaning rules, what each
gold table is for, and any assumptions you had to make.
```

This is a useful pattern in real life: ask Agent to produce a written
explanation that you can paste into a README or a runbook.

## Hands-on exercise (≈ 20 min)

Extend the pipeline with a new gold table called
`gold_cell_site_risk`. It should combine `raw_cell_sites` with the
silver layer of `raw_network_incidents` and surface the worst cell
sites for proactive maintenance.

Suggested prompt:

```
Add a gold table gold_cell_site_risk to the pipeline. For each
cell site, calculate:
  - twelve_month_failures (from raw_cell_sites)
  - congestion_index (from raw_cell_sites)
  - age_years (today - install_date)
  - nearby_incidents_30d: count of silver_network_incidents in the same
    state, started in the last 30 days
  - risk_score: weighted combination, where 50% comes from
    congestion_index, 30% from age, and 20% from
    nearby_incidents_30d, scaled to 0–100.
Carry through latitude/longitude so we can plot this later.
```

Read the diff carefully — pay attention to the weighting and whether
the agent normalises each component before combining. Iterate with
follow-up prompts if you don't like the result.

## Recap

| Step | Time | Takeaway |
|---|---|---|
| 1 | 5 min | Agent mode in Lakeflow can scaffold an entire pipeline from one prompt. |
| 2 | 20 min | Medallion: bronze for schema, silver for cleaning, gold for aggregates. |
| 3 | 10 min | The triage loop is "describe the failure → ask Agent to read & propose a fix → review the diff". |
| 4 | 5 min | Natural-language explanations are a free runbook generator. |
| Exercise | 20 min | Extending a pipeline with a new gold view follows the same loop. |

Next: **[Module 3 — Data Science](03-data-science.md)** uses the gold
layer for segmentation, forecasting, and churn.
