---
name: network-health
description: Cell-site lifecycle and replacement prioritisation. Triggers on cell site risk, replacement plan, congestion, equipment refresh, network capacity.
triggers:
  - cell site risk
  - replacement plan
  - capacity planning
  - network refresh
  - congestion
  - tower failure
---

# network-health — cell-site health and capex prioritisation

Use this when ranking cell sites for replacement or planning a
capacity uplift programme.

## Inputs

* `raw_cell_sites` — id, technology, install_date, twelve_month_failures,
  congestion_index, latitude, longitude.
* `raw_network_incidents` — recent failures by state and severity.
* `raw_usage_events` — `network_type` lets you compare 4G vs 5G load.

## Decision factors

| Factor | Weight (default) | Notes |
|---|---|---|
| `congestion_index` | 50% | Direct measure of saturation. |
| Age (years since `install_date`) | 30% | Older sites fail more often. |
| `nearby_incidents_30d` | 20% | Cluster of P1/P2 incidents around the site. |

Normalise each factor to 0–100 before combining, otherwise congestion
dominates everything.

## Default ranking SQL

```sql
WITH base AS (
  SELECT
    cs.cell_site_id,
    cs.technology,
    cs.state,
    cs.congestion_index,
    DATEDIFF(current_date(), cs.install_date) / 365.0 AS age_years,
    (
      SELECT COUNT(*)
      FROM main.jeremy_herbert_telco_workshop.raw_network_incidents inc
      WHERE inc.state = cs.state
        AND inc.started_at >= current_timestamp() - INTERVAL 30 DAY
    ) AS nearby_incidents_30d,
    cs.latitude, cs.longitude
  FROM main.jeremy_herbert_telco_workshop.raw_cell_sites cs
)
SELECT *,
       100 * (
         0.5 * (congestion_index / 100.0)
       + 0.3 * least(age_years / 20.0, 1.0)
       + 0.2 * least(nearby_incidents_30d / 200.0, 1.0)
       ) AS risk_score
FROM   base
ORDER BY risk_score DESC
LIMIT 50;
```

## What to flag in the reply

* Sites with `risk_score > 75` are short-list candidates for
  replacement this quarter.
* Sites in remote / regional electorates (NT, far-west QLD, WA) need
  longer lead times because of access.
* If `technology` is still pure 4G and congestion > 60, recommend
  evaluation for a 5G upgrade rather than a like-for-like replacement.
