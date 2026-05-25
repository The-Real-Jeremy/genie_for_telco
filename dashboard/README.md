# Dashboard — Optus Telco Analytics

`optus-telco-analytics.lvdash.json` is an importable Lakeview dashboard
for the workshop. It's deliberately small — three pages, ~10 widgets —
so it imports quickly and gives you a baseline to extend in Module 4.

## Pages

| Page | What's on it |
|---|---|
| **Executive Overview** | Four KPI tiles (subscribers, monthly revenue, P1 incidents, congestion), subscribers-by-state bar chart, monthly revenue by plan family. |
| **Network Reliability** | Incidents by cause / severity, top-20 most-congested cell sites table. |
| **Incidents Map** | Point map across Australia coloured by severity, sized by affected subscribers. |

## Import options

### From the UI

1. **Dashboards → New → Import dashboard.**
2. Pick `optus-telco-analytics.lvdash.json`.
3. Choose the target folder.
4. Open the imported dashboard and confirm the dataset references
   resolve to your schema. If you changed `SCHEMA` in the data
   generator, update every dataset's SQL to match.

### From the REST API

```bash
databricks api post /api/2.0/lakeview/dashboards \
  --json @dashboard/optus-telco-analytics.lvdash.json
```

### From a Databricks Asset Bundle

```yaml
resources:
  dashboards:
    optus_telco_analytics:
      display_name: "Optus Telco Analytics"
      file_path: dashboard/optus-telco-analytics.lvdash.json
      warehouse_id: ${var.warehouse_id}
      parent_path: /Workspace/Users/${workspace.current_user.userName}/Dashboards
```

## Extending it

Module 4 walks you through extending this dashboard with custom
calcs, what-if controls, and additional map pages — all driven from
Genie Code's Agent mode.

## Schema reference

Every dataset references `main.jeremy_herbert_telco_workshop`. If
you generated the data into a different schema, do a global
search-and-replace on this file before importing.
