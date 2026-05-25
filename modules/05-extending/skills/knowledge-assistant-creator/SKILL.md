---
name: knowledge-assistant-creator
description: Spin up a Knowledge Assistant grounded in telco documents (plan terms, network status pages, support FAQ). Triggers on create a knowledge assistant, build a RAG bot, ground a chatbot in docs.
triggers:
  - create a knowledge assistant
  - build a RAG bot
  - ground a chatbot in docs
---

# knowledge-assistant-creator — telco Knowledge Assistant

Use this when the user wants a Knowledge Assistant (RAG) over telco
documents.

## Typical document sources

* Plan terms and conditions (PDF)
* Network status / outage pages (HTML)
* Internal support knowledge base (Confluence export)
* Coverage maps (HTML or images with OCR text)

## Recommended setup

1. Land the documents in a Unity Catalog volume.
2. Ingest via the Knowledge Assistant UI or
   `databricks knowledge-assistant create`.
3. Set the embedding model to whatever the workspace default is
   (`databricks-bge-large-en` is a sensible fallback).
4. Configure scope: include only the customer-facing docs unless the
   assistant is internal.

## Guardrails to add as system prompt

```
- Never invent prices, dates, or coverage claims not in the source.
- For outage timings, link to the status page rather than quoting.
- Always cite the source document.
- If unsure, say so and offer to escalate to support.
```

## Sample evaluation prompts

```
- What's included in the POST-M plan?
- When does my contract end? (should defer to billing system)
- Is there an outage in postcode 2000 right now?
- How much does extra data cost per GB?
```
