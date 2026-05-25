# Module 7 — Measuring Genie Code Impact (≈ 30 min)

By this point in the workshop the question shifts from "can it do X?"
to "is it worth it?". This module shows you the two places Optus would
actually look to answer that:

1. **System tables** — quantitative, automatic, already collected
2. **A short survey** — qualitative, self-reported, lightweight

## 7A — System table queries (≈ 15 min)

Open `modules/07-measuring-impact/system_table_queries.py` and run the
queries one at a time.

> The exact system table name has shifted across Databricks releases.
> The current one for assistant interactions is
> `system.access.assistant_events`. If your workspace has a different
> table, swap it in the queries below — the columns are stable.

### Q1 — Total interactions last week

```sql
SELECT COUNT(*) AS interactions_last_week
FROM   system.access.assistant_events
WHERE  event_time >= current_timestamp() - INTERVAL 7 DAY;
```

### Q2 — Top 10 users last 30 days

```sql
SELECT initiated_by, COUNT(*) AS interactions
FROM   system.access.assistant_events
WHERE  event_time >= current_timestamp() - INTERVAL 30 DAY
GROUP BY initiated_by
ORDER BY interactions DESC
LIMIT 10;
```

### Q3 — Daily active users

```sql
SELECT to_date(event_time) AS day,
       COUNT(DISTINCT initiated_by) AS dau
FROM   system.access.assistant_events
WHERE  event_time >= current_timestamp() - INTERVAL 30 DAY
GROUP BY to_date(event_time)
ORDER BY day;
```

### Q4 — Usage by workspace

```sql
SELECT workspace_id, COUNT(*) AS interactions
FROM   system.access.assistant_events
WHERE  event_time >= current_timestamp() - INTERVAL 30 DAY
GROUP BY workspace_id
ORDER BY interactions DESC;
```

### Build a quick dashboard

* **SQL → Dashboards → Create blank**
* Add four widgets: single-value (Q1), bar (Q2), line (Q3), bar (Q4)
* Name it **Genie Code Adoption — Optus Telco Workshop**

## 7B — Import the reference impact dashboard (≈ 10 min)

A pre-built version of the adoption dashboard ships at
`dashboard/optus-telco-analytics.lvdash.json` (the operations
dashboard) and you can build a separate adoption dashboard from the
queries above. Pre-built dashboards are a useful pattern: export to
JSON, store in git, import wherever you need them.

For the analytics dashboard:

1. **Dashboards → New → Import dashboard**.
2. Pick `dashboard/optus-telco-analytics.lvdash.json`.
3. Confirm the dataset references resolve to your schema (rename if
   you changed `SCHEMA`).
4. Click through the widgets. Adjust filter defaults.

## 7C — Impact metrics framework (≈ 5 min)

### Adoption — from system tables

| Metric | Source |
|---|---|
| Total interactions | `COUNT(*)` over assistant events |
| Unique users | `COUNT(DISTINCT initiated_by)` |
| DAU / WAU | Group by date |
| Workspace coverage | Users per workspace / total users |

### Engagement and productivity — from a survey

| Metric | How |
|---|---|
| Sessions / week | "How often did you open Genie Code last week?" |
| Tasks completed | "How many tasks did Genie Code help you finish?" |
| Time saved | "Roughly how much time did Genie Code save you?" |
| Satisfaction | 1–5 CSAT |

### A small survey you can copy-paste

```markdown
## Genie Code — Optus telco workshop survey

1. How often did you open Genie Code last week?
   [ ] Every day  [ ] 3–4 days  [ ] 1–2 days  [ ] Not at all

2. How many tasks did Genie Code help you finish?
   [ ] 0  [ ] 1–3  [ ] 4–10  [ ] More than 10

3. Roughly how much time did Genie Code save you last week?
   [ ] None  [ ] Under 2 hours  [ ] 2–5 hours  [ ] More than 5 hours

4. Which kinds of tasks were fastest with Genie Code?
   [ ] Writing SQL  [ ] Building pipelines  [ ] Dashboards
   [ ] Debugging  [ ] Documentation  [ ] Other: ______

5. How satisfied are you with Genie Code? (1–5)

6. What would make it more useful for you? (free text)
```

Combine the system-table data with the survey for a complete picture.
Pure system-table data tells you who is using it; the survey tells you
*how much it actually helps*.

## Next

**[Module 8 — Guardrails extension](08-guardrails-extension.md)** —
for enterprise and regulated audiences. Optional for standard
workshops; recommended whenever the conversation is about production
adoption.
