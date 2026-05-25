# Module 4 — AI/BI Dashboards Lifecycle (≈ 90 min)

**Storyline.** The COO wants a single dashboard that covers network
reliability, plan revenue, and the customer view — and they want a map
that shows where outages are happening. You're going to build it
end-to-end with Genie Code in Agent mode: from the first blank canvas
through custom calcs, what-if controls, maps, publishing, and even a
deliberate break-and-fix exercise.

**Prereqs.** Module 0 (data) and ideally Module 2 (silver/gold). All
prompts below reference the raw tables for portability; swap in the gold
ones if you've built them.

**Schema:** `main.jeremy_herbert_telco_workshop`.

> A reference dashboard ships with this workshop at
> `dashboard/optus-telco-analytics.lvdash.json`. Import it as a
> baseline, but **build your own from scratch** in this module —
> that's where the learning lives.

## 4A — First pass with Agent mode (≈ 20 min)

1. **New → Dashboard**. Name it **Optus Operations Centre**.
2. Open the Genie Code pane. Make sure it's on **Agent**.
3. Paste this:

```
Build me a telco operations dashboard against main.jeremy_herbert_telco_workshop.
Use raw_subscribers, raw_bills, raw_network_incidents, raw_cell_sites,
and raw_usage_events.

Include:
1. KPI tiles: total subscribers, total monthly revenue (AUD), P1
   incidents in the last 30 days, average congestion_index.
2. A line chart: monthly revenue trend by plan_family.
3. A bar chart: subscribers by state, coloured by segment.
4. A pie chart: subscriber count by plan_family.
5. A stacked bar: network incidents by cause and severity.

Add filters for date range, state, segment.
```

### What you should see

* Several **datasets** materialised under the dashboard
* Widgets arranged into a coherent layout
* Filters at the top wired into the relevant datasets

## 4B — Custom calculations (≈ 15 min)

### 4B.1 Categorical buckets

```
Add a calculated dimension on raw_subscribers that buckets
monthly_price_aud into "budget" (under 35), "standard" (35–80),
"premium" (over 80). Use it as a colour encoding on the revenue bar
chart.
```

### 4B.2 Window-function trend

```
Add a 7-day rolling average to the daily data_mb time series and a
percent-of-total contribution per state.
```

### 4B.3 The four kinds of calc

| Kind | Use case |
|---|---|
| Calculated measure | `SUM(amount_due_aud) / COUNT(DISTINCT subscriber_id)` ARPU |
| Calculated dimension | `CASE WHEN monthly_price_aud < 35 THEN 'budget' ...` |
| LOD (level of detail) | Total revenue across all states for share-of-total |
| Window function | 7-day rolling average, rank by state, running total |

## 4C — Visualisation polish (≈ 10 min)

### 4C.1 Specialised charts

```
Add a gauge widget for average congestion_index by state, a single
big-number KPI for total data terabytes consumed this month, and a
heatmap of incident counts by cause × state.
```

### 4C.2 Conditional formatting

```
On the cell-site table, colour congestion_index cells: red over 80,
amber 60–80, green below 60.
```

If the editor doesn't expose conditional formatting directly, the
fallback is to add a calculated column (e.g. `congestion_band`) and
use it as a colour encoding.

## 4D — Interactivity (≈ 10 min)

### 4D.1 Cross-filtering and drill-through

```
Enable cross-filtering so clicking a state in the bar chart filters
every other widget. Add a drill-through from a state in the bar chart
to a detail page that shows that state's incidents, cell sites, and
top subscribers by data_mb.
```

### 4D.2 Query-based parameter

```
Add a parameter populated from raw_subscribers.plan_code (distinct
values) and use it to filter the revenue widgets.
```

## 4E — What-if + sustainability (≈ 10 min)

### 4E.1 What-if rate change

```
Add a "what-if" page. Let the user enter a percentage uplift on
monthly_price_aud and show projected monthly revenue versus current
revenue.
```

### 4E.2 Sustainability page

```
Add a sustainability page with: total subscribers on 5G-capable plans,
total congestion_index average across the fleet (a rough proxy for
network efficiency), and the fraction of subscribers on paperless
billing.
```

### 4E.3 Narrative widgets

```
Add a short text block above each section so a non-technical exec can
read this dashboard without context.
```

## 4F — Maps (≈ 15 min)

The dataset has lat/lon on `raw_subscribers`, `raw_network_incidents`
and `raw_cell_sites`.

### 4F.1 Incidents map

```
Add a map page. Plot every row in raw_network_incidents using its
latitude/longitude. Colour by severity (P1=red through P4=green).
Size by affected_subscribers. Title: "Incidents — Australia".
```

### 4F.2 Subscriber density

```
Add a density map of subscribers using raw_subscribers latitude /
longitude. Use a hex-bin or heatmap layer. Add a filter for segment.
```

### 4F.3 Overlay: cell sites + incidents

```
Add a page with two overlaid map layers:
  - raw_cell_sites coloured by technology
  - raw_network_incidents coloured by cause
This helps spot whether incidents cluster around older 4G sites.
Add filters for state and technology.
```

## 4G — Publish and share (≈ 10 min)

```
Walk me through the publishing options for this dashboard. What's the
difference between draft and published?
```

Then:

1. **Publish** the dashboard.
2. Use the **Share** dialog to add a colleague or group.
3. Open dashboard settings and set a **weekly scheduled refresh**.

## 4H — Break it and fix it (≈ 10 min)

1. Edit one of the datasets and rename a table reference to something
   that doesn't exist (e.g. `raw_bills` → `raw_billings`).
2. Save. Watch the dependent widget error.
3. In the pane:

```
The monthly revenue widget is broken. Diagnose and fix it.
```

The agent should identify the typo, propose the correct table name,
and let you accept the diff.

## 4I — Dashboards as code (≈ 5 min)

No hands-on, just talking points:

* Dashboards can be **exported as JSON** and version-controlled.
* They can be defined in **Databricks Asset Bundles** (`*.lvdash.json`
  files referenced in `databricks.yml`) and deployed with `databricks
  bundle deploy`.
* The **dashboards REST API** supports create / update / delete /
  share programmatically.

## Hands-on (≈ 15 min)

Build a **Cell Site Reliability** page with:

1. A box plot of `congestion_index` by `state`.
2. A choropleth (or a heatmap if choropleth isn't supported) of
   incident-affected subscribers by state.
3. A table of the worst 20 cell sites by `twelve_month_failures` with
   conditional formatting.
4. Cross-filtering: clicking a state in the choropleth filters the box
   plot and the table.

## Troubleshooting

| Symptom | Try |
|---|---|
| "Invalid widget definition" | Check the dataset SQL — column rename or typo. |
| Filter doesn't affect a widget | The field doesn't exist in that dataset; rebuild the widget or add the field. |
| Empty chart | Run the dataset's SQL in a SQL editor; check the date filter. |
| Slow load | Pre-aggregate in the dataset; reduce the default date window. |

## Recap

* Agent can scaffold an entire dashboard from one prompt.
* "Datasets, widgets, parameters" is the mental model.
* Custom calcs come in four flavours; pick the right one.
* What-if, narrative widgets, and maps are what makes a dashboard
  useful for executives.
* The break-and-fix loop applies to dashboards just like notebooks
  and pipelines.

Next: **[Module 4B — Debugging & Observability](04b-debugging.md)**.
