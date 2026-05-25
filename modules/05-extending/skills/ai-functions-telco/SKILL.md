---
name: ai-functions-telco
description: Use cases for AI SQL functions (ai_classify, ai_extract, ai_query, ai_summarize) in a telco context. Triggers on classify support tickets, summarise incidents, extract complaint reason, ai_ functions.
triggers:
  - classify support tickets
  - summarise incidents
  - extract complaint
  - ai_classify
  - ai_extract
  - ai_query
---

# ai-functions-telco — when to reach for an AI SQL function

These patterns turn unstructured text into structured columns inside
a SQL query.

## ai_classify — categorise text

### NPS comments → promoter / passive / detractor

```sql
SELECT id,
       comment,
       ai_classify(comment, ARRAY('promoter','passive','detractor')) AS bucket
FROM   main.jeremy_herbert_telco_workshop.nps_comments;
```

### Support tickets → category

```sql
SELECT ticket_id,
       summary,
       ai_classify(
         summary,
         ARRAY('billing','coverage','data_speed','device','plan_change','other')
       ) AS category
FROM   <support_table>;
```

## ai_extract — pull a value out of text

### Pull the affected postcode from an incident note

```sql
SELECT incident_id,
       freeform_description,
       ai_extract(freeform_description, ARRAY('postcode')) AS extracted
FROM   <incident_notes>;
```

## ai_query — open-ended Q&A grounded in a passage

Use it for one-off "explain this in plain English" tasks where the
input is short enough to fit.

## ai_summarize — short summary of a long passage

Common pattern: collapse customer complaints into a one-sentence
ticket summary before classifying.

## Performance notes

* Wrap large workloads in a Lakeflow pipeline rather than calling
  these inline on millions of rows in a dashboard.
* Cache the result table — the LLM call is the expensive bit.
