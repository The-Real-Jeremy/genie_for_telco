---
name: genie-space-creator
description: Bootstrap a Genie Space over the workshop tables. Triggers on create a Genie Space, set up a Genie room, genie space for billing.
triggers:
  - create a Genie Space
  - set up a Genie room
  - genie space for
---

# genie-space-creator — set up a Genie Space over the telco tables

Use this when the user asks you to create a Genie Space.

## Defaults

* **Catalog / schema:** `main.jeremy_herbert_telco_workshop`
* **Recommended tables (general purpose):** `raw_subscribers`,
  `raw_bills`, `raw_usage_events`, `raw_network_incidents`
* **Recommended tables (revenue room):** `raw_subscribers`, `raw_bills`,
  `raw_promotions`
* **Recommended tables (network room):** `raw_cell_sites`,
  `raw_network_incidents`, `raw_weather`

## Sample questions to seed

```
- What's our delinquency rate by plan_family this month?
- Which cell sites had the most P1 incidents in NSW last quarter?
- Show me ARPU trend over the last 6 months by state
- Which subscribers are within 60 days of contract end and have a
  delinquent bill?
- Compare data usage between consumer and small_business segments
```

## Instructions block to add to the space

```markdown
Always express revenue in AUD with two decimals.
Use `subscriber_id` as the join key across raw_* tables.
Treat `is_delinquent = true` as the canonical signal for non-payment.
When asked about "5G", filter on `device_supports_5g` AND
a plan with `plan_code` in (POST-M, POST-L, BIZ-S, BIZ-L) (5G-capable).
```

## Output

Return a complete REST API call (`POST /api/2.0/genie/spaces`) that
the user can run, with `display_name`, `description`, the table list,
the sample questions, and the instructions block.
