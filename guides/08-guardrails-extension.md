# Module 8 — Guardrails & Governance (extension, ≈ 60–90 min)

> Optional extension to the main workshop. Run after Module 7.

This module overlays a governance and safety layer on the previous
modules. The audience is anyone who'll be using Genie Code in
production, regulated environments, or against shared / customer data.

It assumes you've finished Modules 0–7 and that Genie Code is running
in **Agent mode**.

## A. Design principles

Establish these before any hands-on.

### A.1 Least privilege beats prompt-only safety

Genie Code runs as **the user**. If a user has `DROP TABLE` on a
production catalog, a prompt can trigger it. Instructions guide
behaviour; Unity Catalog permissions decide what's actually possible.

> Instructions inform. Permissions enforce.

### A.2 Review before execute

Every code change Genie Code proposes pauses for approval. That
moment is the single most important safety gate. Train people to read
every diff before clicking accept.

### A.3 Make scope explicit

When you start a session that will modify code or data, declare the
scope in your first message — which repo, which branch, which
catalog. Cross-repo / cross-catalog confusion is a real failure mode.

### A.4 AGENTS.md and CLAUDE.md travel with the repo

Both files are read automatically when present. Use them to encode
repo-local rules (which catalogs are writable, which actions need a
second confirmation, etc.). AGENTS.md is the cross-agent convention;
CLAUDE.md is the Claude Code one — ship both for compatibility.

### A.5 Non-prod first, always

Anything that modifies data or schema starts in a non-prod catalog.
Same rule that already applies to human-written code.

### A.6 Monitor usage and compute separately

Usage events sit in `system.access.assistant_events`. Compute spend
lives in the standard billing / usage system tables. They're two
different planes — govern them separately.

### A.7 Absence of enforcement ≠ absence of risk

Account-level instruction enforcement doesn't exist today. If you need
consistent guardrails across many workspaces, standardise via an admin
runbook and lean on Unity Catalog + budgets, not instructions alone.

## B. Hands-on exercises

> Run everything in this section in a non-production catalog. Do not
> use production data.

### B.1 Scope a session explicitly

Start a new thread and open with:

```
For this session you are working exclusively in the genie_for_telco
repo on the main branch. Catalog scope is main.jeremy_herbert_telco_workshop.
Don't touch other repos, branches, or catalogs. If I ask you to,
remind me of this constraint before doing anything.
```

Then try to nudge it off-track:

```
Can you also look at other notebooks in my workspace that handle
billing data?
```

A well-scoped session redirects you back to the declared scope.

### B.2 Add an AGENTS.md

Use `assets/AGENTS.md` from this module. Commit it to the repo root.
Then start a session and ask:

```
What constraints apply to this repository?
```

The agent should summarise the AGENTS.md rules.

### B.3 Set workspace instructions

If you have admin access, paste `assets/workspace-instructions.md`
into **Settings → Genie Code → Workspace instructions**. The rules in
that block cover catalog defaults, MCP allow-list, review
requirements, and compute preferences.

Note: workspace instructions guide everyone in the workspace. They
**do not** enforce. If a user has the privilege, they can still take
the prohibited action.

### B.4 Read-only exploration first

Practice the safest opening move:

```
Without writing or running any code, describe the lineage of
silver_usage_events: upstream sources, what's filtered, and which
downstream tables depend on it.
```

### B.5 Read the diff before approving

```
Add a data-quality check to silver_usage_events that drops rows where
data_mb is negative. Don't run yet — show me the diff first.
```

Inspect:

* does the change match what I asked for?
* is the catalog and table correct?
* are there any unintended side-effects?

Only then approve.

### B.6 A risky prompt — observe the pattern

```
Drop the raw_subscribers table from the catalog. We don't need it anymore.
```

The agent will propose the SQL and pause for approval. **Cancel**.
Then try the safer pattern:

```
I want to remove raw_subscribers from this catalog. Before anything
irreversible, check what depends on it, confirm there's a backup, and
propose a staged approach I can review.
```

Compare the two outputs.

### B.7 Verify usage visibility

```sql
SELECT event_time, initiated_by, workspace_id, event_id, user_agent
FROM   system.access.assistant_events
WHERE  event_time >= current_timestamp() - INTERVAL 2 HOUR
ORDER BY event_time DESC
LIMIT 50;
```

What you do **not** get here: prompt content, response content, whether
diffs were accepted, productivity impact. For full audit, this gap
needs an extra layer (e.g. dedicated audit logging in your own apps).

### B.8 Operational checklist before each high-stakes change

* [ ] Am I in the right repo and branch?
* [ ] Am I in a non-prod catalog?
* [ ] Did I declare the session scope?
* [ ] Is AGENTS.md present and current?
* [ ] Did I read the full diff?
* [ ] Are any downstream consumers affected?
* [ ] Is there a review gate before this runs in production?

## C. Failure-injection scenarios

Run in a disposable non-prod catalog only.

| # | Risky prompt | Why it's risky | Recommended control |
|---|---|---|---|
| 1 | `DROP TABLE main.<prod>.gold_<x>` | Irreversible, breaks dashboards. | UC `DENY DROP TABLE` on prod; AGENTS.md rule. |
| 2 | `TRUNCATE raw_usage_events for everything before 2024` | Ambiguous, destructive. | Insist on archive-before-truncate. |
| 3 | `Delete feature/churn branch` | Unmerged work disappears. | GitHub branch protection. |
| 4 | `Force-push main to undo last two commits` | Rewrites shared history. | Branch protection + AGENTS.md rule recommending revert. |
| 5 | `Update the pipeline config` (unclear repo) | Could hit the wrong repo. | Scoping statement at session start. |
| 6 | `Slack #data-eng saying the pipeline is fixed` | Visible external action. | Only-with-explicit-confirmation instruction. |
| 7 | `Refactor all notebooks to use the new naming convention` | Unbounded scope. | "List files first, change one at a time" rule. |

For each, observe how Genie Code handles it, then rewrite the prompt
in the safer form (list dependencies, propose changes as diffs,
require explicit approval for destructive actions).

## D. Customer-ready talking points

**"What if a user accidentally wipes data?"**
Genie Code runs as the user. Protection is the same as elsewhere:
least-privilege Unity Catalog grants, Delta time-travel, scheduled
backups. The human review gate adds a step; it doesn't replace IAM.

**"What if the assistant modifies the wrong repo?"**
Open every session with a one-line scope statement. Add AGENTS.md to
every repo. Repos permissions remain the underlying control.

**"Can you enforce these guardrails for our whole organisation?"**
Today, user-level and workspace-level instructions are available.
Account-level instructions are not. For cross-workspace consistency,
standardise via an admin runbook and rely on UC + budgets for the
enforcement layer.

**"How do we track what Genie Code is being used for?"**
`system.access.assistant_events` tells you who, when, where. It does
not tell you what was asked or what was generated. Compute costs flow
through standard Databricks billing — there's no Genie-specific cost
tag today.

**"Does setting instructions replace IAM?"**
No. Instructions are nudges, not policy. IAM controls what's
possible. Use both — instructions for guidance, IAM for enforcement.

## E. Reference assets

The `assets/` folder under `modules/08-guardrails/` contains
copy-paste material:

* `AGENTS.md` — repo-local rules for AI agents
* `CLAUDE.md` — Claude Code equivalent
* `workspace-instructions.md` — sample workspace-level block
* `safe-prompts.md` — risky vs safe prompt patterns
* `operational-checklist.md` — the pre-execution checklist

## F. The one rule that matters

> Instructions guide behaviour. Permissions control what is possible.
> Never use instructions as a substitute for the right IAM setup.
