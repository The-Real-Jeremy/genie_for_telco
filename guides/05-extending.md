# Module 5 — Extending Genie Code (≈ 75 min)

This module is about everything you can do to make Genie Code smarter
about *your* world: user-level instructions, workspace-level
instructions, Agent Skills, MCP integrations, and image uploads.

**Schema:** `main.jeremy_herbert_telco_workshop`
**Skills directory:** `/Users/<your-email>/.assistant/skills/`

## 5A — User-level instructions (≈ 15 min)

User-level instructions apply to every Genie Code response you get
(except Quick Fix and Autocomplete). They live in a Markdown file in
your home folder.

1. Open Genie Code → settings (gear icon) → **User instructions**.
2. Click **Add instructions file**. This creates `.assistant_instructions.md`
   under your user folder.
3. Paste the following and save:

```markdown
## Code conventions
- Use PySpark, not pandas, for anything over ~1M rows
- Three-part Unity Catalog names (catalog.schema.table) always
- Currency: AUD with two decimal places
- Data volumes in MB or GB — never KB
- Stick to PEP 8 line length unless wrapping would obscure intent
- Prefer Plotly with the "plotly_dark" template

## Domain context
- I work at an Australian mobile carrier with ~50K subscribers
- Plan families: prepaid, postpaid, business
- Peak hours: 17:00–22:00 local time
- Network metrics that matter: dropped-call rate, congestion_index,
  P1/P2 incident count, ARPU
- Subscribers are joined to bills/usage/promotions on subscriber_id
```

4. Test it. Start a fresh thread and ask:

```
Show me the monthly data trend for business customers by state.
```

What you should notice: PySpark code, three-part names, AUD formatting
where revenue appears, and a Plotly chart with the dark theme. None of
that needed to be said in the prompt — the instructions did the work.

### When to use it

Instructions are a force-multiplier. Use them for:

* coding conventions you'd otherwise repeat in every prompt
* domain vocabulary (e.g. "ARPU", "P1 incident") that you don't want
  to define every time
* preferred libraries
* preferred catalog / schema defaults

Keep the file short. Long instructions eat context window. Edit them
as your conventions evolve.

## 5B — Workspace-level instructions (≈ 10 min)

Workspace-level instructions apply to *every user* in the workspace.
Only workspace admins can set them.

A good split:

| Concern | User instructions | Workspace instructions |
|---|---|---|
| Personal style | ✓ | |
| Org-wide naming standards | | ✓ |
| Compliance constraints | | ✓ |
| Domain vocabulary | ✓ | |
| Catalog defaults | | ✓ |
| Approved MCP integrations | | ✓ |

Example workspace block (for admins to paste):

```markdown
## Optus telco workshop — workspace standards
- Default catalog: main; default schema: jeremy_herbert_telco_workshop
- Three-part naming, every time
- No SELECT * in dashboards or scheduled queries
- Notebooks must start with a title markdown cell
- Never read from or write to anything prefixed prod_ without an
  explicit confirmation in chat
```

Workspace instructions cannot be disabled by individual users. They
guide behaviour but they do not *enforce* — IAM and Unity Catalog do.

## 5C — Agent Skills (≈ 35 min)

### 5C.1 What a skill is

A **Skill** is a reusable capability you place under
`/Users/<email>/.assistant/skills/`. Each one is a folder with a
`SKILL.md` (required) and optional supporting files. The `SKILL.md`
front-matter tells Genie Code when to load the skill; the body is the
domain knowledge.

This workshop ships ten telco-themed skills in three tiers:

| Tier | Type | Skills |
|---|---|---|
| 1 | Knowledge | `telco-analytics`, `regulatory-acma`, `customer-comms`, `network-health` |
| 2 | AI functions | `ai-functions-telco` |
| 3 | Resource creators | `genie-space-creator`, `dashboard-deployer`, `job-deployer`, `pipeline-scaffolder`, `knowledge-assistant-creator` |

Skills auto-load when the prompt matches their triggers. You can also
@-mention one explicitly, e.g. `@telco-analytics`.

### 5C.2 Walk-through: `telco-analytics`

1. Open `/Users/<email>/.assistant/skills/telco-analytics/SKILL.md`.
2. Read the front-matter and the KPIs section.
3. In Agent mode, try:

```
Calculate our P1-incident MTTR for last month, broken down by state.
```

The agent should know what MTTR is and which columns to use,
because the skill told it.

4. Now try an explicit mention:

```
@telco-analytics What's our ARPU trend over the last 6 months by
plan_family?
```

### 5C.3 All ten skills, one prompt each

For each skill, open the `SKILL.md` first, then run the prompt:

| Skill | Try |
|---|---|
| `telco-analytics` | "Calculate our network MTTR by state" |
| `regulatory-acma` | "Do we meet the ACMA 99.95% network availability target?" |
| `customer-comms` | "Draft a network-outage notification SMS in 160 chars" |
| `network-health` | "Which cell sites are highest risk for replacement this quarter?" |
| `ai-functions-telco` | "Classify these support tickets by category" |
| `genie-space-creator` | "Create a Genie Space for our subscriber and bills tables" |
| `dashboard-deployer` | "Deploy the Optus Operations dashboard" |
| `job-deployer` | "Schedule the telco pipeline as a nightly job at 02:00 Sydney time" |
| `pipeline-scaffolder` | "Scaffold a medallion pipeline over raw_usage_events" |
| `knowledge-assistant-creator` | "Create a Knowledge Assistant from our plan terms PDFs" |

### 5C.4 Hands-on (≈ 15 min)

**Exercise 1 — Extend `telco-analytics`.** Add a new KPI for **5G
attach rate**: the fraction of subscribers on a plan that supports 5G
who have a `device_supports_5g = true` device. Edit `SKILL.md` and add
a bullet under KPIs. Re-test with `@telco-analytics what's our 5G
attach rate by state?`.

**Exercise 2 — Add an `ai_classify` use case.** Under
`ai-functions-telco/SKILL.md`, add a use case for **NPS verbatim
classification** with labels (`promoter`, `passive`, `detractor`).
Trigger it with `@ai-functions-telco classify these NPS comments`.

**Exercise 3 — Customise `genie-space-creator`.** Add three
telco-specific sample questions to the skill, e.g.:

```
- What's our delinquency rate by plan_family this month?
- Which cell sites had the most P1 incidents in NSW last quarter?
- Show me ARPU trend over the last 6 months
```

Re-test by asking the skill to create a Genie Space and verify the
generated config includes your sample questions.

## 5D — MCP integration (≈ 15 min, optional)

MCP (Model Context Protocol) lets Genie Code call external tools as if
they were native. Examples that matter for a telco SA:

* **GitHub MCP** — search a repo, create PRs from chat.
* **Genie Space MCP** — let an agent query a published Genie Space.
* **Unity Catalog Functions** — UC functions exposed as tools.

Talking points only:

* Each MCP server contributes **tools** (callable) and **resources**
  (read-only).
* MCP is enabled per-user today (Settings → MCP integrations). There
  is no workspace-level allowlist yet.
* Document your approved MCP list in workspace instructions; that's
  the closest thing to enforcement available.

## 5E — Image upload (≈ 5 min)

Genie Code can read images. Useful for translating whiteboard diagrams
into code.

1. Sketch a quick data flow on paper or in a tool — for example
   "`raw_usage_events` → bronze → silver (dropped nulls) → gold (daily
   per state)".
2. Snap a photo or take a screenshot.
3. In the pane, click the attachment icon, upload the image, and add:

```
Implement the data flow in this image against
main.jeremy_herbert_telco_workshop. Bronze tables in
bronze_*, silver in silver_*, gold in gold_*.
```

The agent should reason from the image and propose the implementation.

## Checklist

- [ ] Created `.assistant_instructions.md` with telco conventions
- [ ] Tested before/after on a representative prompt
- [ ] Walked through workspace-level vs user-level decisions
- [ ] Loaded `telco-analytics` and ran KPI queries
- [ ] Did at least one of the three extension exercises
- [ ] (Optional) Discussed MCP boundaries
- [ ] Uploaded a diagram and let the agent implement it

Next: **[Module 6 — GenAI Observability](06-genai-observability.md)**.
