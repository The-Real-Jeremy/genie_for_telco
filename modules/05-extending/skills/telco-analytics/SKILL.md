---
name: telco-analytics
description: KPIs and data dictionary for an Australian mobile carrier. Triggers on questions about ARPU, churn, MTTR, network availability, 5G attach rate, congestion, or anything tying revenue / usage / incidents together.
triggers:
  - ARPU
  - MTTR
  - churn
  - 5G attach
  - congestion
  - SAIDI
  - network availability
  - reliability KPI
---

# telco-analytics — domain context for an Australian mobile carrier

You are advising on analytics for an Australian carrier with ~50K
subscribers. The workshop schema is
`main.jeremy_herbert_telco_workshop`. Default to PySpark + Unity
Catalog three-part naming.

## Tables you can rely on

| Table | What it has |
|---|---|
| `raw_subscribers` | One row per subscriber. `subscriber_id` is the join key everywhere. |
| `raw_usage_events` | Hourly voice / SMS / data. `data_mb` carries DQ issues — handle nulls and negatives. |
| `raw_bills` | Monthly bills in AUD. `is_delinquent` flags non-payment. |
| `raw_network_incidents` | Outages with `started_at`, `ended_at`, `severity` (P1–P4), `affected_subscribers`. |
| `raw_cell_sites` | Towers / radios. `technology` (4G/4G+/5G), `congestion_index` (0–100). |
| `raw_promotions` | Retention offers. `accepted` is the conversion flag. |
| `raw_weather` | Daily per state, for correlation with incidents. |

## KPIs

* **ARPU (Average Revenue Per User)** — `SUM(amount_due_aud) /
  COUNT(DISTINCT subscriber_id)`, grouped by month and plan_family.
* **Delinquency rate** — share of bills with `is_delinquent = true`,
  per `billing_period`.
* **MTTR (Mean Time To Recover)** — average
  `duration_minutes` on incidents grouped by `severity`.
* **Network availability** — 1 − (sum of P1 incident-minutes /
  total-minutes-in-window), per state.
* **Congestion** — average `congestion_index` across active cell
  sites, per state and technology.
* **5G attach rate** — share of subscribers whose plan supports 5G AND
  whose `device_supports_5g` is true.
* **Promo acceptance rate** — share of promotions with
  `accepted = true`, per `promo_kind`.

## Stylistic preferences

* Currency: AUD, two decimal places.
* Data volume: MB or GB. Never bytes or KB.
* Window definitions: prefer "last 30 days" rolling windows for
  operational KPIs and calendar months for finance KPIs.
* When summarising for executives, lead with the headline number
  followed by the period and the comparison (vs last period).
