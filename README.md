# SOULLESS Opportunity Intake Pack

A small synthetic opportunity-intake and settlement-classification pack for local agents. It distinguishes payer-controlled authority, freshness, zero-cost eligibility, nonwithdrawable credits and verified settlement. It does NOT replace Knolo's Evidence Gate claim/certificate verifier and does not inspect actual wallets or private information. All inputs are invented examples. A receipt proves the integrity of the rule lookup, not buyer truth or actual payment.

## Reproduce the offline tests

Python 3 standard library:

    python3 -m unittest -v
    python3 triage.py fixtures.json --as-of 2026-12-25T12:00:00Z

21 tests passed. Review attestations in input are not independent source validation. Do not mix currency amounts. No wallet access, hosted model or paid service is required.

## Genuine local Knolo receipt

Tested Node 24.24.0, CLI 6.2.13, Box 0.1.4, MCP 0.2.6, Core 6.2.7, Tools 0.2.5, Exchange 0.1.3. Exact pins and package-lock included. With network access to the official npm registry, install locally with lifecycle scripts disabled:

    npm ci --ignore-scripts --no-audit --no-fund
    bash build_receipt.sh

The runner uses fresh synthetic homes and local stdio only. It builds and mounts an exact Knowledge Image, executes a lookup and exports, verifies and cites a redacted query receipt. A fresh build may have a different timestamp/digest; the included receipt must match its included exact image.

Recorded verification:
- Image SHA-256: 769ec45b7694cc39f1fb74f4c9acc2cea2c4779b7d752d9349da1f95fb777550
- State root: sha256-23fb4643785d4d29056b63613b04160eabf985cd8397df66fe9afbde8f9d38b8
- Receipt: qr_2fd6e71b99374d94b3f0a614
- Query: opportunity intake pack source authority settlement
- Replay verified: true, one hit, caller redacted.
- Tampering with the receipt pack byte digest caused verification failure (exit 1).
- Citation: receipts/cite.json.
- Image/receipt files under receipts/ can be verified without generating a new image:

    ./node_modules/.bin/knolo receipt verify receipts/result.receipt.json --pack receipts/skills.v5
    ./node_modules/.bin/knolo receipt cite receipts/result.receipt.json --pack receipts/skills.v5

## Challenge readiness and rights

This standalone synthetic Lane 3 pack is prepared for the [Knolo challenge #294](https://github.com/HiveForensics-AI/knolo-core/issues/294). AI assistance (OpenAI Dot/Codex) was used to generate and test the original Python code, rule text, synthetic examples and package. The human account owner authorized this public release, and is responsible for any separately approved contest submission. Publication of this repository does not establish a contest submission, award or payment.

Original contributions are licensed under Apache-2.0; see LICENSE. Third-party dependencies retain their respective licenses. The `private` npm flag prevents accidental npm publication.
