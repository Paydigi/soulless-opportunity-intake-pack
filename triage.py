"""Offline screening. Inputs are explicit human-reviewed observations, not live truth."""
import argparse, datetime as dt, json
from collections import defaultdict

def timestamp(value):
    if not isinstance(value, str): return None
    try:
        x = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        return x.astimezone(dt.timezone.utc) if x.tzinfo else None
    except (ValueError, OverflowError): return None

def integer(value, *, positive=False):
    return type(value) is int and value >= (1 if positive else 0)

def known_id(row):
    a, b = row.get("organizer"), row.get("listing_id")
    if not isinstance(a,str) or not a.strip() or not isinstance(b,str) or not b.strip():
        raise ValueError("canonical organizer and listing ID required")
    return a.strip(), b.strip()

def audit(rows, payments, as_of, max_age_days=7):
    now = timestamp(as_of)
    if now is None or not integer(max_age_days):
        raise ValueError("timezone-aware as_of and nonnegative integer age required")
    groups = defaultdict(list)
    payment_keys = defaultdict(set)
    for payment in payments:
        pid = payment.get("settlement_id")
        if isinstance(pid,str) and pid.strip(): payment_keys[pid].add(known_id(payment))
    for row in rows: groups[known_id(row)].append(row)
    result = []
    for key, group in sorted(groups.items()):
        official = [(timestamp(r.get("observed_at")), r) for r in group
                    if r.get("authority") == "official" and r.get("source_verified") is True]
        valid = [(t,r) for t,r in official if t is not None and t <= now]
        reasons, blocks = [], []
        selected = {}
        if not valid:
            reasons.append("no_current_official_observation")
        else:
            latest = max(t for t,_ in valid)
            snapshots = [r for t,r in valid if t == latest]
            selected = min(snapshots, key=lambda r: json.dumps(r,sort_keys=True))
            # Tie disagreement over decision fields, not source URL alone.
            fields = ("status","expires_at","assigned","participant_allowed","ai_allowed",
                      "entry_fee_cents","scope_match","route_permitted","payout_kind","currency","reward_cents","funding")
            signature = lambda r: json.dumps([r.get(f) for f in fields],sort_keys=True)
            if len({signature(r) for r in snapshots}) > 1:
                reasons.append("conflicting_official_observations")
                selected = {}
            if now - latest > dt.timedelta(days=max_age_days):
                reasons.append("stale_official_observation")
            if selected:
                status = selected.get("status")
                expiry = timestamp(selected.get("expires_at"))
                if status in ("closed","cancelled","awarded") or (expiry is not None and expiry <= now):
                    blocks.append("closed_or_expired")
                elif status != "open": reasons.append("open_status_unknown")
                if selected.get("expires_at") is not None and expiry is None:
                    reasons.append("invalid_expiry")
                if selected.get("assigned") is True: blocks.append("assigned")
                elif selected.get("assigned") is not False: reasons.append("assignment_unknown")
                for f in ("participant_allowed","ai_allowed","scope_match","route_permitted"):
                    if selected.get(f) is False: blocks.append(f+"_false")
                    elif selected.get(f) is not True: reasons.append(f+"_unknown")
                fee = selected.get("entry_fee_cents")
                if integer(fee) and fee > 0: blocks.append("positive_entry_fee")
                elif not integer(fee): reasons.append("entry_fee_unknown")
                payout = selected.get("payout_kind")
                if payout == "closed_loop": blocks.append("nonwithdrawable_credit")
                elif payout not in ("cash","withdrawable_crypto"):
                    reasons.append("cashout_unknown")
                if not integer(selected.get("reward_cents"), positive=True):
                    reasons.append("reward_unknown")
                if not isinstance(selected.get("currency"),str) or not selected["currency"].strip():
                    reasons.append("currency_unknown")
        status = "BLOCKED" if blocks else ("CONDITIONAL" if reasons else "QUALIFIED")
        funding = selected.get("funding")
        if funding not in ("headline","escrow_observed","funded_organizer","none"):
            funding = "unknown"
        # Settlements are a distinct dataset, not an offer. Positive amount + an
        # independent reviewed settlement evidence reference and matching identity.
        seen, settled, invalid = set(), defaultdict(int), 0
        claims = [p for p in payments if known_id(p) == key]
        for p in sorted(claims,key=lambda x:json.dumps(x,sort_keys=True)):
            pid = p.get("settlement_id")
            observed = timestamp(p.get("observed_at"))
            currency = p.get("currency")
            ref = p.get("evidence_ref")
            if not (p.get("status")=="settled" and p.get("independently_reviewed") is True
                    and p.get("payout_kind") in ("cash","withdrawable_crypto")
                    and observed is not None and observed <= now and isinstance(pid,str) and pid.strip()
                    and isinstance(currency,str) and currency.strip() and isinstance(ref,str) and ref.strip()
                    and integer(p.get("amount_cents"),positive=True)
                    and len(payment_keys[pid]) == 1):
                invalid += 1
                continue
            # Conflicting independently reviewed copies of a settlement are not counted.
            matches = [q for q in claims if q.get("settlement_id")==pid]
            sig = lambda q:(q.get("amount_cents"),q.get("currency"),q.get("status"),q.get("payout_kind"))
            if any(sig(q)!=sig(p) for q in matches): invalid += 1; continue
            if pid not in seen:
                settled[currency] += p["amount_cents"]
                seen.add(pid)
        result.append(dict(organizer=key[0], listing_id=key[1], eligibility=status,
            blocks=sorted(blocks), unknowns=sorted(reasons), funding_signal=funding,
            payment_state="SETTLED_EVIDENCE" if seen else ("UNVERIFIED_PAYMENT" if claims else "NO_PAYMENT"),
            settled_cents_by_currency=dict(sorted(settled.items())),
            rejected_payment_records=invalid, observations=len(group),
            authority="official" if selected else "none_selected",
            offer_reward_cents=selected.get("reward_cents"), offer_currency=selected.get("currency")))
    return result

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("fixture")
    p.add_argument("--as-of",required=True)
    a=p.parse_args()
    with open(a.fixture,encoding="utf-8") as f: data=json.load(f)
    print(json.dumps(audit(data["observations"],data["payments"],a.as_of),indent=2,sort_keys=True))
