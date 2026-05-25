# Workspace instructions — Optus telco workshop

Paste this into **Settings → Genie Code → Workspace instructions** as
a workspace admin. Adjust as needed for your environment.

```markdown
## Optus telco workshop — workspace standards

### Scope
- Default catalog: main
- Default schema: jeremy_herbert_telco_workshop
- Never read from or write to catalogs prefixed prod_ without an
  explicit confirmation in chat.

### Code style
- Three-part Unity Catalog naming (catalog.schema.table) always
- PySpark over pandas for data > 1M rows
- AUD currency, two decimals
- Data volumes in MB or GB only

### Review
- Propose changes as diffs first; never auto-run code that modifies
  data or schema
- For DROP / TRUNCATE / DELETE / INSERT OVERWRITE: pause and require
  explicit confirmation
- Flag any operation that cannot be easily reversed

### External tools
- GitHub MCP: approved for read/write on connected repos
- Glean MCP: read-only knowledge lookup
- All other MCP servers: ask before using

### Compute
- Prefer the attached cluster or default SQL warehouse
- Don't start new clusters without confirmation
- No unfiltered scans on raw_usage_events (10M+ rows) in interactive
  sessions
```
