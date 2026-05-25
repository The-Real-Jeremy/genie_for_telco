---
name: customer-comms
description: Templates for subscriber notifications — outage updates, plan changes, overage warnings, retention offers. Triggers on draft an SMS, network outage notification, customer comms, send a message to customers.
triggers:
  - draft an SMS
  - outage notification
  - customer comms
  - notify customers
  - retention message
---

# customer-comms — drafting subscriber notifications

Use this when the user wants help drafting messages to subscribers.

## House style

* SMS: 160 characters max. Lead with the carrier name in
  square brackets, then the change, then the next action.
* Email subject: under 60 characters. No emoji.
* Body: short paragraphs, plain English, no marketing language unless
  the request explicitly asks for it.
* Australian English: "mobile" not "cell", "postcode" not "ZIP".

## Templates

### Outage notification (SMS)

```
[Optus] Network issue affecting {STATE} since {LOCAL_TIME}. We're
working on it. Updates at status.optus.com.au/{INCIDENT_ID}.
```

### Outage update (SMS)

```
[Optus] Service in {AREA} is now restored. Sorry for the disruption —
no action needed from you.
```

### Overage warning (SMS)

```
[Optus] You've used {USED_GB} GB of your {INCLUDED_GB} GB plan. Extra
data is AUD {RATE}/GB. Add a top-up at my.optus.com.au.
```

### Plan change confirmation (Email subject + opening)

```
Subject: Your new {PLAN_NAME} plan starts {EFFECTIVE_DATE}

Hi {NAME},

Your new {PLAN_NAME} plan starts on {EFFECTIVE_DATE}. From then on
you'll have {INCLUDED_GB} GB per month at AUD {MONTHLY_PRICE}.
```

### Retention offer (SMS)

```
[Optus] As a thank-you for being with us {TENURE_YEARS}+ years, here's
{CREDIT_AUD} off your next bill. Applied automatically.
```

## Edge cases to watch

* Don't promise restoration times unless the operations team has
  confirmed them.
* Don't quote dollar figures without two decimal places.
* If the message refers to an outage, include the incident_id so
  customer service can reference it.
