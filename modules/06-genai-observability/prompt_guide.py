# Databricks notebook source
# MAGIC %md
# MAGIC # Module 6 — GenAI observability prompts
# MAGIC See `guides/06-genai-observability.md`.

# COMMAND ----------

prompts = {
    "capabilities": """
What capabilities are available in this MLflow context?
""",
    "list_recent": """
List the 10 most recent traces in this experiment, with status.
Then list the evaluation datasets.
""",
    "failing_24h": """
Show me failing traces in the last 24 hours.
""",
    "empty_retrieval": """
Find traces where the retriever returned zero results. For each one,
show the question that was asked.
""",
    "top_tokens": """
Which spans consume the most tokens? Aggregate over the last 7 days
and show the top 10.
""",
    "deep_dive": """
Trace ID <abc123> returned an incorrect answer about a subscriber's
contract end date. Walk me through the spans, find the failure point,
and tell me what to change.
""",
    "evaluation_setup": """
Set up an mlflow.genai.evaluate() run for my care agent with
Correctness and RetrievalGroundedness scorers. Use the existing
"billing_qa_v1" evaluation dataset.
""",
    "eval_dataset": """
Create a 20-pair evaluation dataset for an Optus care agent that
answers billing questions. Mix of question types: balance lookup,
overage explanation, plan-change requests, payment-date lookup, and
contract end-date. Save it as an MLflow dataset.
""",
    "latency_compare": """
What are the P50 and P95 end-to-end latencies in this experiment?
Compare this week to last week.
""",
    "instrumentation": """
Add tracing to my care agent code. Use autolog where possible and
fall back to @mlflow.trace decorators on custom functions. Add span
attributes for subscriber_id, plan_family, and query_type.
""",
}

for name, body in prompts.items():
    print(f"--- {name} ---")
    print(body)
