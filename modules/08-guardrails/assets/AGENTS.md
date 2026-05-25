# genie_for_telco — instructions for AI coding agents

This repository is a demo / training workshop, not a production system.

## Repo purpose

Genie Code workshop for an Australian mobile carrier (Optus). Synthetic
data only; ~50K subscribers across the 8 AU states/territories.

## Branch rules

* Feature branches: `feature/<short-description>`
* Never push directly to `main` — open a PR
* Roll back with `git revert`, never `git push --force` on `main`

## Catalog / schema rules

* Default to `main.jeremy_herbert_telco_workshop`
* Never write to anything prefixed `prod_` without explicit user
  confirmation in chat
* Stick to the bronze_*, silver_*, gold_* naming for derived tables

## Actions that require a second confirmation

* `DROP TABLE`, `DROP SCHEMA`, `DROP CATALOG`
* `TRUNCATE`, bulk `DELETE` without a `WHERE` clause
* Any change to a `prod_*` catalog
* `git push --force` on any branch
* Sending messages via external MCP (Slack, email, Jira) without
  prior approval from the user

## Code style

* PySpark, not pandas, for anything over ~1M rows
* Three-part Unity Catalog naming (catalog.schema.table)
* AUD currency formatting with two decimals
* Add data-quality checks to silver-layer transformations
* No `SELECT *` in dashboards or scheduled queries

## Documentation expectations

* When adding a new gold table, also update `README.md` with a row
  describing it
* When fixing a bug in the broken-notebook scenarios, add a brief note
  in the relevant guide explaining the change
