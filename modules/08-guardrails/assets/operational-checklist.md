# Operational checklist — before approving any Genie Code change

Use this as a training reference and apply it explicitly for high-stakes
changes (destructive SQL, scheduled pipeline edits, anything touching
shared state).

## Scope

* [ ] I know which repo and branch the session is operating on
* [ ] I stated the scope explicitly at the start of the session
* [ ] AGENTS.md is present and up to date

## Target

* [ ] The target catalog is not a production catalog (or I have
      confirmed prod intent explicitly)
* [ ] The target schema and table are exactly what I intended
* [ ] I verified this by reading the proposed SQL / code, not just
      the summary

## Change review

* [ ] I read the full diff
* [ ] No unexpected DROP / TRUNCATE / bulk DELETE
* [ ] The change does not affect any table I cannot restore
* [ ] Downstream dependencies have been considered

## After execution

* [ ] The change produced the expected result
* [ ] No unexpected tables were modified
* [ ] Usage is visible in `system.access.assistant_events`
* [ ] A commit or PR was created to document the change
