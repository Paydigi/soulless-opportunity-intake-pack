---
name: opportunity-intake-pack
description: Classify synthetic bounty observations by source authority, freshness, zero-cost eligibility, and settlement evidence.
---

# Opportunity Intake Pack

Use only the supplied observations, never a private credential or live wallet. This is a conservative screening rule, not a financial or legal determination.

## Source authority

A canonical identity is the organizer namespace plus its listing ID. Deduplicate observations of that identity; don't count aggregators as additional opportunities. A payer-controlled official listing supersedes aggregator claims, even when the aggregator is newer. Require a timezone-aware observation not in the future; stale official information cannot be replaced by a fresh index. Equally dated disagreeing official observations require review.

## Eligibility

Only current official open and unassigned listings with verified participant and AI-use permissions, explicit zero entry cost, matching scope and a permitted submission route can qualify. An expired or closed listing, an assignment to another party, a positive entry cost, or nonwithdrawable closed-loop credit blocks zero-cost cash eligibility. Unknown conditions stay conditional; an explicitly prohibited entrant is blocked. Prize contests are competitive, not guaranteed work.

## Funding and payment

Track funding evidence independently from eligibility. A prize headline, escrow indicator or promise is not a payment, even if a listing is qualified. A settlement requires independently observed evidence attributed to the same canonical listing and a positive amount; a claim, queued payout or site-credit balance does not count. Never add amounts across currencies. A receipt proves integrity of the rule lookup, not truth of a buyer claim or receipt of real money. All demo inputs are fictitious.

## Synthetic intake examples

- Organizer Alpha listing 101 appears on two fictional mirrors. Treat these as one listing and require the organizer's current terms.
- Organizer Beta listing 202 advertises a USD 50 reward but asks for a positive submission fee: zero-cost eligibility is blocked.
- Organizer Gamma listing 303 offers nonwithdrawable points only: it is not cash income.
- Organizer Delta listing 404 has a fictional independently reviewed USD 25 settled receipt with a unique reference. Count this one fictional settlement once, separately from advertised rewards.

These examples demonstrate opportunity intake and settlement classification only. They are not actual listings, wallets, or payments, and do not replace Knolo's own Evidence Gate claim/certificate verifier.
