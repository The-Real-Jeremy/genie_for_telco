---
name: dashboard-deployer
description: Deploy a Lakeview dashboard from a JSON definition. Triggers on deploy our dashboard, publish the dashboard, push the dashboard to a workspace.
triggers:
  - deploy our dashboard
  - publish the dashboard
  - push the dashboard
---

# dashboard-deployer — deploy a Lakeview dashboard

Use this when the user wants to deploy or publish a dashboard from a
JSON file (typically `dashboard/optus-telco-analytics.lvdash.json`).

## Recommended flow

1. Read the JSON. Confirm the catalog / schema references match the
   target workspace.
2. Use the **Lakeview API** (`POST /api/2.0/lakeview/dashboards`) or
   a Databricks Asset Bundle (`databricks bundle deploy`).
3. After deploying, publish to make it read-only for end users.

## Asset Bundle pattern

```yaml
resources:
  dashboards:
    optus_telco_analytics:
      display_name: "Optus Telco Analytics"
      file_path: dashboard/optus-telco-analytics.lvdash.json
      warehouse_id: ${var.warehouse_id}
      parent_path: /Workspace/Users/${workspace.current_user.userName}/Dashboards
```

## REST API pattern

```bash
databricks api post /api/2.0/lakeview/dashboards \
  --json @dashboard/optus-telco-analytics.lvdash.json
```

Then publish:

```bash
databricks api post /api/2.0/lakeview/dashboards/<id>/publish
```

Always show the user the proposed command before running it.
