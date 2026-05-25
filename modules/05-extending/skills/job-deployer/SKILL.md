---
name: job-deployer
description: Schedule a notebook or pipeline as a Databricks job. Triggers on schedule as a job, run nightly, run every morning, create a Databricks job.
triggers:
  - schedule as a job
  - run nightly
  - run every morning
  - create a Databricks job
---

# job-deployer — schedule a notebook or pipeline

Use this when the user wants to schedule something.

## Defaults

* **Time zone:** `Australia/Sydney`
* **Notification on failure:** the requester's email
* **Cluster:** serverless if available; otherwise a small jobs cluster

## DAB snippet

```yaml
resources:
  jobs:
    optus_telco_nightly:
      name: Optus Telco — nightly ETL
      tasks:
        - task_key: pipeline
          pipeline_task:
            pipeline_id: ${resources.pipelines.optus_telco_pipeline.id}
      schedule:
        quartz_cron_expression: "0 0 2 * * ?"
        timezone_id: Australia/Sydney
      email_notifications:
        on_failure: ["${workspace.current_user.userName}"]
```

## REST API one-liner

Use `databricks jobs create --json '<payload>'`. Show the payload before
sending it.

## What to confirm with the user

* The exact schedule (UTC offset matters in winter / summer in AU)
* Who should be notified on failure
* Whether to deploy the job in disabled state and enable manually
