# Module 3 — Data Science with Agent Mode (≈ 60 min)

**Storyline.** Marketing wants subscriber segments to power retention
campaigns. Capacity planning needs a forward view of data traffic.
Customer ops needs a churn-risk model so they can intervene early.
You'll build all three with Genie Code in Agent mode — describing the
intent in English, letting the agent do the feature engineering and
modelling.

**Schema:** `main.jeremy_herbert_telco_workshop`.

## Data context

| Table | Useful columns |
|---|---|
| `raw_subscribers` | `subscriber_id`, `segment`, `plan_family`, `plan_code`, `signup_date`, `contract_end_date`, `device_supports_5g`, `loyalty_member`, `latitude`, `longitude` |
| `raw_bills` | `subscriber_id`, `billing_period`, `amount_due_aud`, `overage_gb`, `is_delinquent` |
| `raw_usage_events` | `subscriber_id`, `event_timestamp`, `data_mb`, `voice_minutes`, `sms_count`, `network_type` |
| `raw_promotions` | `subscriber_id`, `promo_kind`, `accepted`, `credit_aud` |
| `raw_network_incidents` | `state`, `severity`, `started_at`, `affected_subscribers` |

**Join key everywhere:** `subscriber_id`.

## Part A — Subscriber segmentation (≈ 25 min)

### A.1 New notebook + agent mode

**New → Notebook**, name it **Optus subscriber segments**. Open the
Genie Code pane and switch to **Agent**.

### A.2 First prompt

```
Segment our subscribers using usage and billing behaviour. Use
main.jeremy_herbert_telco_workshop.raw_subscribers joined to
raw_bills on subscriber_id and raw_usage_events on subscriber_id.

Engineer at least: average monthly data_mb, peak-to-offpeak data ratio,
average voice_minutes, overage frequency, delinquency rate, tenure in
months, plan_family. Cluster into a small number of meaningful groups
and visualise both the cluster sizes and the feature distributions
inside each cluster.
```

### A.3 What you should see

* Exploratory data sampling and column profiling
* Feature engineering with windowed aggregates
* A clustering step (typically K-Means with elbow-method selection)
* Plots: cluster sizes, feature distributions per cluster, geographic
  spread if it pulls lat/lon

### A.4 Follow-ups worth asking

```
Give each cluster a human-friendly name and a one-sentence description.
Which one should we target with a 5G upgrade offer, and why?
```

```
Add a feature for whether the subscriber is within 90 days of their
contract_end_date. Re-cluster and tell me if it changes anything.
```

## Part B — Data-traffic forecasting (≈ 20 min)

### B.1 The prompt

```
Build a forecast of daily total data_mb per state for the next 14
days. Source: main.jeremy_herbert_telco_workshop.raw_usage_events
aggregated daily, joined to raw_weather on (date, state). Include
temperature and is_heatwave as features — usage spikes when people
stay indoors.
```

### B.2 What to look for

* Daily aggregation and join to weather
* Lag features, day-of-week, public-holiday flags if applicable
* A model — usually Prophet or a gradient-boosted regressor
* A forecast-vs-actuals plot for the holdout window

### B.3 Scenario test

```
Hold all else constant, but simulate a 5-degree-above-average week.
Re-forecast and tell me where capacity will be tightest by state.
```

## Part C — Churn risk (≈ 15 min)

### C.1 Define and train

```
Build a churn prediction model. Define churn as: contract_end_date
within the next 60 days AND at least one delinquent bill in the
previous 6 months. Use raw_subscribers joined to raw_bills and
raw_usage_events.

Features should include: tenure, plan_family, overage frequency,
delinquency count, average daily data_mb, voice_minutes trend over the
last 60 days, whether the subscriber has been targeted by retention
promotions, and the count of P1/P2 network incidents in their state in
the last 90 days.

Train a classifier, report ROC-AUC, feature importance, and the
top-100 highest-risk subscribers.
```

### C.2 Connect it back to Part A

```
For each cluster from the segmentation, what's the average predicted
churn probability? Recommend one intervention per cluster.
```

## Hands-on (≈ 20 min)

Use Agent to analyse **promotion effectiveness** by segment:

```
Analyse main.jeremy_herbert_telco_workshop.raw_promotions joined to
raw_subscribers and raw_bills. For each promo_kind, compute the
acceptance rate, the average credit_aud paid, and the change in
average monthly bill amount in the 3 months after acceptance vs the
3 months before. Break it down by segment and plan_family.

Which combination of promo_kind and segment gives the best
post-promotion retention (proxied by lower delinquency)?
```

Read the agent's output critically. Common things to push back on:
* Did it actually control for selection bias (people who accept
  promotions may be different from people who don't)?
* Did it pick a sensible "before" window?
* Did it pool across all subscribers, or compute the metric per
  subscriber and then average?

## Recap

| Part | Time | Takeaway |
|---|---|---|
| A | 25 min | Agent does the exploration + feature engineering + clustering loop on one prompt. |
| B | 20 min | Forecasting + scenario modelling: describe the scenario, get back a forecast. |
| C | 15 min | Churn models can link back to your earlier segmentation work, which is more useful than either in isolation. |
| Exercise | 20 min | Promotion-effectiveness analysis stresses the agent on causal-inference reasoning. |

Next: **[Module 4 — Dashboards](04-dashboards.md)** uses the gold layer
to build an executive view in AI/BI.
