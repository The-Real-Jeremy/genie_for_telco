# Genie Code for Telco — Optus Workshop

A modular, hands-on workshop for learning **Databricks Genie Code** in a
telco context. Participants take the role of a data team inside an
Australian mobile carrier and use Genie Code to ship the analytics that
the business would actually ask for: usage breakdowns, network
reliability views, churn risk, and a multi-page operations dashboard —
all driven by natural language.

The workshop mirrors the format of the original
[`genie_for_energy`](https://github.com/sourabhghose/genie_for_energy)
lab by Sourabh Ghose. Same module count, same teaching arc, same
deliberately-broken notebooks for the debugging modules — but every
storyline, dataset, prompt, and exercise is re-authored for telco so
Optus participants see their own world.

## Theme

**Optus Telco Analytics Platform** — analytics for 50,000 mobile
subscribers across all eight Australian states and territories. The
synthetic dataset covers subscribers, hourly usage events (voice / SMS /
data), monthly bills in AUD, network incidents, weather, the cell-site
inventory, and retention promotions. Latitude / longitude are included on
subscribers, incidents and cell sites so the dashboards have something to
plot on a map.

## Quick start

1. Open the workspace and clone or import this repository into a Databricks
   workspace folder.
2. Run **`setup/generate_telco_data.py`** as a notebook on serverless
   compute (or any cluster). It populates the 7 tables under
   `main.jeremy_herbert_telco_workshop` in roughly 2–3 minutes.
3. Open **`guides/00-setup.md`** and follow the modules in order — or
   pick the ones that match the time you have.

### Prerequisites

* Databricks workspace with Unity Catalog enabled
* Genie Code enabled, including **Agent mode** preview
* **Partner-powered AI features** turned on (Agent mode depends on this)
* A SQL warehouse or general-purpose cluster for the dashboards / queries

## Repository layout

```
genie_for_telco/
├── README.md                       — this file
├── images/                         — screenshots referenced by the guides
├── setup/
│   └── generate_telco_data.py      — synthetic data generator
├── guides/                         — participant guides, one per module
│   ├── 00-setup.md
│   ├── 01-fundamentals.md
│   ├── 02-data-engineering.md
│   ├── 03-data-science.md
│   ├── 04-dashboards.md
│   ├── 04b-debugging.md
│   ├── 05-extending.md
│   ├── 06-genai-observability.md
│   ├── 07-measuring-impact.md
│   └── 08-guardrails-extension.md
├── modules/
│   ├── 01-fundamentals/
│   │   └── telco_data_explorer.py      — 3 planted bugs
│   ├── 02-data-engineering/
│   │   └── prompt_guide.py
│   ├── 03-data-science/
│   │   └── prompt_guide.py
│   ├── 04-dashboards/
│   │   └── prompt_guide.py
│   ├── 04b-debugging-observability/
│   │   ├── prompt_guide.py
│   │   └── broken_notebook.py          — 4 planted bugs
│   ├── 05-extending/
│   │   └── skills/                     — telco-themed Agent Skills
│   ├── 06-genai-observability/
│   │   └── prompt_guide.py
│   ├── 07-measuring-impact/
│   │   └── system_table_queries.py
│   └── 08-guardrails/
│       ├── assets/
│       └── facilitator/
└── dashboard/
    ├── optus-telco-analytics.lvdash.json   — importable Lakeview dashboard
    └── README.md
```

## Modules

| #  | Module                  | Time  | Genie Code surface | What you build                                                                 |
|----|-------------------------|-------|--------------------|--------------------------------------------------------------------------------|
| 0  | Setup                   | 15 m  | —                  | Generate data, enable features, verify access                                  |
| 1  | Fundamentals            | 60 m  | Notebooks (Chat)   | Slash commands, inline assistant, autocomplete, fix planted bugs               |
| 2  | Data Engineering        | 60 m  | Lakeflow (Agent)   | A bronze → silver → gold pipeline over the telco tables                        |
| 3  | Data Science            | 60 m  | Notebooks (Agent)  | Subscriber segmentation, data-traffic forecasting, churn risk                  |
| 4  | Dashboards              | 90 m  | Dashboards (Agent) | Multi-page operations dashboard, custom calcs, what-ifs, map views             |
| 4B | Debugging               | 60 m  | All surfaces       | Cross-surface debugging, broken notebook, pipeline triage                      |
| 5  | Extending               | 75 m  | All                | Custom instructions, telco Agent Skills, MCP integration                       |
| 6  | GenAI Observability     | 60 m  | MLflow (Agent)     | Trace analysis and evaluation for a sample care-agent                          |
| 7  | Measuring Impact        | 30 m  | System tables      | Adoption queries, ROI framework                                                |
| 8  | Guardrails (extension)  | 60–90 | All                | Governance, repo-local instructions, failure-injection scenarios               |

## Suggested formats

| Time     | Format                  | Modules                       |
|----------|-------------------------|-------------------------------|
| 90 min   | Lightning demo          | 0 + 1 (partial) + 4 (partial) |
| 2 hours  | Feature showcase        | 0 + 1 + 4 (partial)           |
| Half day | Core workshop           | 0 + 1 + 2 + 3                 |
| Half day | Ops focus               | 0 + 1 + 2 + 4 + 5             |
| Full day | Complete workshop       | 0–7                           |
| Full day+| Enterprise / regulated  | 0–8 (includes guardrails)     |

## Synthetic dataset at a glance

| Table                  | Rows     | Notable columns                                                                |
|------------------------|----------|--------------------------------------------------------------------------------|
| `raw_subscribers`      | 50 K     | `subscriber_id`, `plan_code`, `plan_family`, `segment`, `device_supports_5g`, lat/lon |
| `raw_usage_events`     | ~10 M    | `event_timestamp`, `data_mb`, `voice_minutes`, `sms_count`, `network_type`     |
| `raw_bills`            | ~600 K   | `billing_period`, `amount_due_aud`, `overage_gb`, `is_delinquent`              |
| `raw_network_incidents`| ~5 K     | `cause`, `severity` (P1–P4), `duration_minutes`, `affected_subscribers`, lat/lon |
| `raw_weather`          | ~2.2 K   | Daily per state, `is_heatwave`, `is_heavy_rain`                                |
| `raw_cell_sites`       | ~2 K     | `technology` (4G / 4G+ / 5G), `congestion_index`, lat/lon                      |
| `raw_promotions`       | ~20 K    | `promo_kind`, `accepted`, `credit_aud`, `target_kpi`                           |

### Planted data-quality issues

* ~2% of `raw_usage_events.data_mb` are null
* ~0.1% of `raw_usage_events.data_mb` are negative (impossible)
* ~0.5% of `raw_bills` rows are duplicated by `bill_id`
* ~1% of `raw_network_incidents` are future-dated

## A note on attribution

The pedagogical structure (the module split, the teaching arc, the
"intentional bug per surface" pattern) is taken from the
`genie_for_energy` workshop linked above. All prose, datasets, prompts,
notebooks, and dashboards in this repository are original work written
for an Optus / telco audience.

## Next

Open **[`guides/00-setup.md`](guides/00-setup.md)** to start.
