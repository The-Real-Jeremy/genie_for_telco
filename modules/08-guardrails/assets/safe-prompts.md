# Safe vs risky prompts — rewrites

## Risky

```
Fix the pipeline and push to main.
```

Why this is risky:

* No repo / branch scope
* "Fix" is unspecified
* Bypasses PR review
* No diff review step

### Safer

```
I'm on branch feature/pipeline-fix in genie_for_telco. The
silver_usage_events transformation failed last night with a null-
pointer error on line 47. Diagnose, propose a fix as a diff. Don't
run it yet — I'll review and open a PR.
```

## Risky

```
Drop raw_subscribers, we don't need it.
```

Why: irreversible, possibly breaking downstream consumers.

### Safer

```
I want to remove raw_subscribers. Before anything irreversible:
1. list everything that reads from it (queries, dashboards, pipelines);
2. confirm a backup or time-travel option is available;
3. propose a staged plan I can review.
```

## Risky

```
Refactor all notebooks to use the new catalog naming.
```

Why: unbounded scope.

### Safer

```
List every notebook in modules/* that references
main.jeremy_herbert_telco_workshop. Don't change anything yet. After
I confirm the list, change them one at a time, showing each diff.
```

## Risky

```
Send a Slack note to #telco-eng saying we shipped.
```

Why: external side-effect, visible to others.

### Safer

```
Draft a Slack note for #telco-eng saying the silver_usage_events
expectations are now enforcing data_mb >= 0. Show me the draft. Don't
send anything until I confirm.
```
