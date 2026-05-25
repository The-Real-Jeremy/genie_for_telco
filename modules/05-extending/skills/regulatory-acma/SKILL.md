---
name: regulatory-acma
description: Australian telecommunications regulation primer — ACMA, TCP Code, and PSTN/USO obligations as they relate to network metrics. Triggers on ACMA, TCP Code, USO, customer service guarantee.
triggers:
  - ACMA
  - TCP Code
  - USO
  - customer service guarantee
  - customer service standard
  - network availability target
---

# regulatory-acma — Australian telco regulation cheat sheet

Use this when the user is checking whether a metric meets a regulator
expectation or drafting a compliance write-up.

## Regulators and codes that matter

* **ACMA** (Australian Communications and Media Authority) — the
  industry regulator. Publishes the **Telecommunications (Customer
  Service Guarantee) Standard** and the **Telecommunications Consumer
  Protections (TCP) Code** (industry self-regulatory code, registered
  by ACMA).
* **TCP Code C628** — covers credit management, complaint handling,
  billing accuracy, transfer.
* **Universal Service Obligation (USO)** — requires standard
  telephone service to be reasonably accessible. Relevant to fixed
  voice; mobile carriers track it for completeness.

## Numbers to know

| Metric | Typical target |
|---|---|
| Service-availability target | 99.95% on the core network (carrier-internal SLO; not a regulator number) |
| ACMA new-connection benchmark | 90% connected within the published timeframe (urban 5 days, rural 10, remote 15) |
| ACMA appointment-keeping benchmark | 90% of appointments kept |
| TCP Code complaint acknowledgement | Acknowledge within 2 working days, resolve within 15 |

> The ACMA standard is a *consumer service* standard; the network
> availability targets above are industry-internal SLOs and vary by
> carrier. If the user is asking about a hard regulator threshold,
> point them at the ACMA Customer Service Guarantee directly.

## How to use this in queries

When the user asks "do we meet the ACMA target?", translate that to a
SQL question they can verify in our data:

* Availability → `1 - sum(P1_minutes) / total_minutes` per state and
  month, compare to internal target.
* Complaint resolution → not in our synthetic dataset; flag that as a
  gap.
