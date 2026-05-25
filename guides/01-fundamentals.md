# Module 1 — Genie Code Fundamentals (≈ 60 min)

This module is a complete tour of Genie Code's day-to-day surface area:
slash commands, the inline assistant, autocomplete, context references,
error-handling, and natural-language filtering. By the end you should
be comfortable enough to reach for Genie Code reflexively when you'd
otherwise alt-tab to a search engine.

Everything in this module uses **Chat** mode. Agent mode shows up in
Module 2 onwards.

**Prereq:** finish [Module 0 — Setup](00-setup.md) so the tables exist.

## 1A — The pane itself (≈ 5 min)

Open the Genie Code icon in the top right of any notebook. You'll see:

* a chat-style prompt at the bottom
* the **Chat ⇄ Agent** toggle next to it
* in the header: **New thread**, **History** (past conversations),
  **Settings** (custom instructions), and a close button

Two things to internalise:

1. **Genie Code sees the cell you have selected.** Slash commands
   operate on it. If you forget to select a cell, you'll get generic
   advice instead of advice about your code.
2. **Generated code can be executed in a side panel.** Read it first.
   "Run" does not equal "correct."

## 1B — Slash commands (≈ 15 min)

The workshop's data-explorer notebook (`modules/01-fundamentals/telco_data_explorer.py`)
has been seeded with three small bugs. Open it now and keep it on screen
for the next sections.

### `/explain`

Select the cell that loads `raw_usage_events`. Type `/explain` in the
Genie Code pane and press Enter. You should get a sentence-level
explanation: "this cell reads the usage events table and shows a sample
of rows." Add `line-by-line` or `in two sentences` to control the
verbosity.

### `/fix`

Run the cell labelled **Bug 1** (it computes an average over a column
that doesn't exist). When the cell errors, either:

* click **Diagnose Error** in the inline error banner, or
* select the cell and type `/fix` in the pane.

You should see a proposed diff that changes `data_used_mb` to `data_mb`.
Click **Accept**, re-run, and the cell should produce a number.

> The fix does not auto-run the cell. Read the diff before accepting it,
> and re-run the cell afterwards.

### `/doc`

Select any code cell (the descriptive-stats cell is a good target).
Type `/doc`. Genie Code proposes a docstring or a leading comment.
Accept or reject like any other diff.

### `/optimize`

Create a new cell with this deliberately ugly SQL:

```sql
SELECT *
FROM main.jeremy_herbert_telco_workshop.raw_usage_events
WHERE data_mb > 10
```

Select the cell and type `/optimize`. The suggestions you should see:

* project only the columns you actually need
* add a date predicate so the optimiser can prune partitions
* consider an aggregation if you're really after a summary

### `/prettify`

Paste this into a new cell:

```python
df=spark.table("main.jeremy_herbert_telco_workshop.raw_usage_events")
out=df.agg({"data_mb":"avg"}).collect()[0][0]
print(out)
```

Select it, run `/prettify`. The diff should add whitespace and
line breaks without changing the behaviour.

### `/findTables`

In the prompt box type:

```
/findTables network reliability and outages
```

Genie Code searches Unity Catalog metadata and surfaces
`raw_network_incidents` and `raw_cell_sites`. The same command finds
feature tables, online tables, and views.

### `/findQueries`

```
/findQueries monthly bill totals by state
```

This finds saved queries in your workspace. If you haven't built any
yet you'll get an empty result — that's fine, the command itself is the
point.

### `/repairEnvironment`

Add a cell with a deliberately broken pin:

```
%pip install pandas==0.0.1
```

Run it. When it fails, look for the small Genie Code icon in the
environment panel at the bottom-right. Click it. Genie Code will offer
to pin to a working version or remove the constraint.

## 1C — The inline assistant (≈ 10 min)

The inline assistant lives inside the cell. Press **Cmd+I** (Mac) or
**Ctrl+I** (Windows) in an empty cell — a text input appears.

Try:

```
For the last 14 days of raw_usage_events, calculate average daily data_mb
per subscriber segment. Use main.jeremy_herbert_telco_workshop.
```

Press Enter. Genie Code drops a code block into the cell. Run it.

### Autocomplete

In a new cell, start typing:

```python
df = spark.read.table("main.jeremy_herbert_telco_workshop.
```

Wait a beat — Genie Code suggests `raw_subscribers`, `raw_usage_events`,
etc. **Tab** accepts. Same applies to column names once a table is
referenced.

### Comment-to-code

In a new cell, type just a comment and press Enter:

```python
# Top 5 cell sites by 12-month failure count
```

Genie Code suggests the code that implements the comment. If you don't
see a suggestion, **Option+Shift+Space** (Mac) or **Ctrl+Shift+Space**
(Windows) triggers it manually.

## 1D — Context with @ (≈ 10 min)

In the pane, type `@` and start typing `raw_network`. Select
`raw_network_incidents`. Then add a question:

```
What's the median duration of P1 incidents in this table over the last
90 days?
```

Genie Code can see the schema, so it picks the right column names. Try
adding a second table with **Add context** — for example,
`raw_cell_sites` — then ask:

```
For the top 10 worst-performing cell sites by twelve_month_failures,
how many incidents in raw_network_incidents do we have in the same
state? Express it per 1,000 subscribers.
```

The same `@` trick works for notebooks and queries, not only tables.

### Natural-language Catalog Explorer

In the left nav, open **Catalog → main →
jeremy_herbert_telco_workshop → raw_subscribers**. In the data preview
there's a search / filter box that accepts natural language. Try:

```
business segment subscribers on 5G plans in Western Australia
```

The preview filters in place — no SQL required.

## 1E — Errors and debugging (≈ 15 min)

The data explorer notebook contains three deliberate bugs. Find and fix
each one with Genie Code.

| Bug | Surface | Hint |
|---|---|---|
| 1 | Wrong column name | The cell labelled "Bug 1" tries to average a column whose real name is similar but not identical. |
| 2 | Missing import | The cell labelled "Bug 2" uses `F.col(...)` without importing functions. `/fix` will add the import. |
| 3 | Wrong join key | The cell labelled "Bug 3" joins subscribers and bills on the wrong column. The cell runs but produces an empty result. Tell Genie Code: "this join should be on subscriber_id on both sides." |

Bug 3 is the most interesting one — it's a *semantic* bug, not a syntax
error. Watch how Genie Code handles it when you describe the problem in
words rather than expecting a diagnose-error button.

## 1F — Natural-language filtering on table output (≈ 5 min)

Run any cell that displays a DataFrame (the "subscribers preview" cell
at the top of the explorer works). In the rendered table, look for the
filter icon. Click it and type:

```
business segment, 5G-capable device, postcode starting with 20
```

The grid filters in place. No SQL editing.

## Hands-on (≈ 10 min)

Pick any three of these and complete them with Genie Code:

1. Use `/explain` on the first cell of `telco_data_explorer.py`, then ask
   for a one-sentence executive summary.
2. Use the inline assistant to write a query that finds the **top 5
   postcodes by total `data_mb` for January 2025**.
3. Write a cell that errors (e.g. import something that doesn't exist),
   then use `/fix` to repair it.
4. Use `@raw_promotions` plus a chat prompt to compute the **acceptance
   rate** of each `promo_kind`.
5. Use `/optimize` on a deliberately wide SQL query
   (`SELECT * FROM raw_bills WHERE is_delinquent`) and adopt at least
   one of the suggestions.

## Recap

| Surface | Trigger | Best for |
|---|---|---|
| Slash commands | `/<command>` in the pane | Operations on the selected cell |
| Inline assistant | Cmd+I / Ctrl+I in a cell | Generating code where you'll edit it |
| Autocomplete | Tab inside a string or identifier | Table / column names |
| Context refs | `@` in the prompt, **Add context** | Pointing Genie Code at a specific asset |
| Diagnose / `/fix` | Error banner or slash | Fixing whatever the runtime just complained about |
| Table filter | Filter icon on a displayed DataFrame | Slicing results without rewriting SQL |

Next: **[Module 2 — Data Engineering](02-data-engineering.md)** moves
into Agent mode and builds a real medallion pipeline.
