# Module 6 — GenAI Observability (≈ 60 min)

When you open Genie Code from an MLflow experiment, it gains a special
kind of context — it can see traces, prompts, evaluation datasets, and
labelling sessions tied to that experiment. This module is a tour of
what that unlocks, framed around a hypothetical Optus "care agent"
that answers subscriber billing questions.

You need an MLflow experiment with some GenAI traces in it. If you
don't have one, run any of the example traced agents in your
workspace, or instrument a small RAG demo (Module 6D walks you through
that).

## 6A — What you can do from MLflow context (≈ 10 min)

1. Open **MLflow → Experiments** and pick an experiment with traces.
2. Open Genie Code from the experiment page.
3. In the pane, ask:

```
What capabilities are available in this MLflow context?
```

You should see something like:

* **Traces** — search and analyse execution spans / token usage
* **Prompts** — saved prompt versions for comparison
* **Datasets** — evaluation datasets (Q&A pairs, test sets)
* **Evaluations** — scorer results (Correctness, Safety,
  RetrievalGroundedness, etc.)
* **Labelling sessions** — human feedback

Sanity check:

```
List the 10 most recent traces in this experiment, with status.
Then list the evaluation datasets.
```

## 6B — Trace analysis (≈ 20 min)

### 6B.1 Find what's broken

```
Show me failing traces in the last 24 hours.
```

You'll get a list of traces with status FAILED or ERROR. Drill into
one of them to see span detail.

### 6B.2 RAG-specific: empty retrieval

```
Find traces where the retriever returned zero results. For each one,
show the question that was asked.
```

These are the "no context, garbage answer" cases. They're worth
finding because they often correspond to gaps in your knowledge base
that you can address by adding documents.

### 6B.3 Cost / latency drivers

```
Which spans consume the most tokens? Aggregate over the last 7 days
and show the top 10.
```

Then:

```
For those top spans, what's the P50 and P95 latency?
```

### 6B.4 Deep-dive a bad trace

Pick a specific trace ID (or describe symptoms):

```
Trace ID <abc123> returned an incorrect answer about a subscriber's
contract end date. Walk me through the spans, find the failure point,
and tell me what to change.
```

The agent should narrate the trace: retrieval → LLM call → response.
Common failure modes you'll hear about: stale documents, prompt that
doesn't surface key fields, model hallucinating numbers.

## 6C — Evaluation (≈ 20 min)

### 6C.1 Set up scorers

```
Set up an mlflow.genai.evaluate() run for my care agent with
Correctness and RetrievalGroundedness scorers. Use the existing
"billing_qa_v1" evaluation dataset.
```

You'll get Python that loads the dataset, references the agent, and
calls `mlflow.genai.evaluate()`.

### 6C.2 Build a dataset

```
Create a 20-pair evaluation dataset for an Optus care agent that
answers billing questions. Mix of question types: balance lookup,
overage explanation, plan-change requests, payment-date lookup, and
contract end-date. Save it as an MLflow dataset.
```

The agent should produce ~20 question/expected-answer pairs and the
code to register them.

### 6C.3 Compare runs

```
What are the P50 and P95 end-to-end latencies in this experiment?
Compare this week to last week.
```

The agent can chart or table this; either is fine. Use the comparison
to talk about regression detection.

## 6D — Instrumentation (≈ 10 min)

If you have a small chatbot or RAG agent of your own, ask Genie Code
to add instrumentation:

```
Add tracing to my care agent code. Use autolog where possible and
fall back to @mlflow.trace decorators on custom functions. Add span
attributes for subscriber_id, plan_family, and query_type so I can
filter traces later.
```

You'll get back a code patch that:

* enables `mlflow.genai.autolog()`
* decorates relevant functions with `@mlflow.trace`
* uses `mlflow.start_span(...)` for any custom step the autolog
  doesn't cover
* sets span attributes via `mlflow.update_current_trace(attributes=...)`

Run a query against the instrumented agent and verify the trace shows
up in the experiment.

## Checklist

- [ ] Opened Genie Code from an MLflow experiment
- [ ] Listed traces and evaluation datasets
- [ ] Ran trace analysis: failing traces, empty retrievals, token-heavy spans
- [ ] Deep-dove at least one trace
- [ ] Set up an evaluation with Correctness + RetrievalGroundedness
- [ ] Created a 20-pair telco billing eval dataset
- [ ] Queried P50 / P95 and compared periods
- [ ] Generated instrumentation code for your own agent

Next: **[Module 7 — Measuring Impact](07-measuring-impact.md)**.
