# Module 4B — Debugging & Observability (≈ 60 min)

**Storyline.** It's a Monday morning. The overnight pipeline failed,
a key SQL is suddenly 10× slower than last week, and the operations
dashboard shows yesterday's data. You'll work through realistic
break-fix scenarios across notebooks, the SQL editor, and a Lakeflow
pipeline — using Genie Code as your triage partner.

**Schema:** `main.jeremy_herbert_telco_workshop`.

## Section A — Notebook debugging (≈ 20 min)

Open `modules/04b-debugging-observability/broken_notebook.py`. It has
**four** planted scenarios.

### A.1 Cascade rename

Cells 1–3 set up a usage DataFrame and rename `subscriber_id` to
`sub_id`. Cell 4 then aggregates using `subscriber_id`, which no
longer exists.

Run cells 1–4 in order. Cell 4 fails. Open the pane and ask:

```
Cell 4 just failed. Trace the column name back to where it was
introduced and propose a fix.
```

Expected: the agent walks back to the rename in cell 3 and proposes
either reverting the rename or using `sub_id` in cell 4.

### A.2 Slow scan

Cell 5 aggregates `raw_usage_events` (10M+ rows) over the full range
with no filter and no projection. Run it — it'll be slow.

```
This aggregation is far too slow. Suggest at least two optimisations
and apply them.
```

Expected suggestions: a date filter (e.g. last 30 days), explicit
projection of only the columns the aggregate needs, and possibly a
sample for exploratory work.

### A.3 Missing package

Cell 6 imports `prophet`. Most fresh runtimes don't have it. Run it,
get `ModuleNotFoundError`, then:

```
Fix the missing prophet import — install it for me.
```

Expected: a `%pip install prophet` cell, a `%restart_python`, then a
re-run of the import.

### A.4 Wrong churn threshold (semantic)

Cell 7 implements a churn flag with a thresholding mistake — it flags
~95% of subscribers as churn-risk because it uses the wrong column
and the wrong comparator. Inspect the output, then:

```
The churn flagging looks obviously wrong — almost everyone is flagged.
Diagnose and fix.
```

Expected: the agent spots that the condition uses `monthly_price_aud`
where it should use `is_delinquent`, and that the comparator is
inverted.

## Section B — SQL editor (≈ 15 min)

Open a SQL editor with Genie Code enabled.

### B.1 Alias mismatch and missing GROUP BY

Paste this and ask the agent to fix it:

```sql
SELECT  s.state,
        SUM(b.amount_due_aud) AS total_revenue_aud
FROM    main.jeremy_herbert_telco_workshop.raw_subscribers   subs
JOIN    main.jeremy_herbert_telco_workshop.raw_bills          b
  ON    subs.subscriber_id = b.subscriber_id
GROUP BY s.state;
```

```
Fix this SQL — it has errors.
```

The agent should fix the alias mismatch (`s` vs `subs`) and ensure the
group-by columns match the projection.

### B.2 Partition-less scan

Run an unfiltered aggregate against `raw_usage_events`. Note the
runtime. Then:

```
This scan is slow. Propose a partition-friendly version that limits
to the last 30 days only.
```

### B.3 Reading query profiles

After a query finishes, open the **Query Profile** panel. Find the
stages, shuffle, and skew metrics. Drop into the pane and ask:

```
Explain the slow stage in this profile and tell me what would speed
it up.
```

This is a particularly useful pattern — the agent can parse query
profile output as text and turn it into prose.

## Section C — Lakeflow pipeline debugging (≈ 15 min)

Open the pipeline you built in Module 2 (or build a small one over
`raw_usage_events`).

### C.1 Inject a failure

Pick one:

* Change a source table name to one that doesn't exist.
* Introduce a schema mismatch — cast a string column to int.
* Add an expectation that the current data cannot satisfy (e.g.
  `data_mb > 0` without dropping the negative rows first).

Run the pipeline; observe failure in the event log.

### C.2 Triage with Genie Code

```
Read the pipeline event log and the failing transformation file.
Explain what failed and propose a minimal fix.
```

### C.3 System tables for forensics

After the run, in a SQL editor:

```sql
SELECT *
FROM   system.lakeflow.job_run_timeline
WHERE  workspace_id = current_workspace_id()
ORDER BY start_time DESC
LIMIT 20;
```

Walk participants through the Matrix and Gantt views in the Jobs UI
and how to correlate a run row with the offending task.

## Section D — Proactive monitoring (≈ 10 min)

Discussion, not hands-on:

* Pipeline notifications (email, Slack, webhook) for failed and
  long-running runs.
* Event hooks: on-success triggers a downstream job; on-DQ-failure
  pings the data owner.
* The pattern of layering automated alerts on top of the system tables
  rather than scraping the UI.

## Hands-on (≈ 10 min)

1. Add an expectation that fails on current data — e.g.
   `affected_subscribers <= 5000` against `silver_network_incidents`,
   which will fail on the high end.
2. Run the pipeline; let it fail on DQ.
3. Use Genie Code to identify the failing expectation and propose
   either dropping the offending rows or raising the threshold.
4. Configure an email alert on the pipeline.
5. Query `system.lakeflow.pipelines` (and related tables) for the
   failure record.

## Recap

| Surface | What Genie Code does |
|---|---|
| Notebook | Trace errors back across cells, propose imports, optimise slow scans, fix semantic bugs when you describe them. |
| SQL editor | Fix syntax/alias errors, add partition filters, interpret query-profile output. |
| Pipeline | Read the event log, diagnose the failing transformation, propose a fix as a diff. |
| All of the above | Works best when you describe what you expected vs what you got — not just "fix it". |

Next: **[Module 5 — Extending Genie Code](05-extending.md)**.
