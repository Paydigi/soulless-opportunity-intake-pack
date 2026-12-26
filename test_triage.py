import copy, unittest
from triage import audit
NOW="2026-12-25T12:00:00Z"
BASE=dict(organizer="demo-org",listing_id="A",authority="official",source_verified=True,
    source_url="https://example.invalid/listings/A",observed_at="2026-12-25T10:00:00Z",
    status="open",expires_at="2026-12-28T00:00:00Z",assigned=False,participant_allowed=True,
    ai_allowed=True,entry_fee_cents=0,scope_match=True,route_permitted=True,
    payout_kind="cash",currency="EUR",reward_cents=2500,funding="headline")
PAY=dict(organizer="demo-org",listing_id="A",settlement_id="demo-1",
    currency="EUR",amount_cents=2500,status="settled",payout_kind="cash",
    evidence_ref="SYNTHETIC-EVIDENCE-1",independently_reviewed=True,observed_at=NOW)
def check(*rows,payments=()):
    return audit(list(rows),list(payments),NOW)[0]
class TestAudit(unittest.TestCase):
    def test_open_offer_not_payment(self): self.assertEqual((check(BASE)["eligibility"],check(BASE)["payment_state"]),("QUALIFIED","NO_PAYMENT"))
    def test_aggregator_newer(self):
        r=check(BASE|dict(status="closed"),BASE|dict(authority="aggregator",observed_at=NOW))
        self.assertEqual((r["eligibility"],r["observations"]),("BLOCKED",2))
    def test_aggregator_only(self): self.assertEqual(check(BASE|dict(authority="aggregator"))["eligibility"],"CONDITIONAL")
    def test_credit(self): self.assertIn("nonwithdrawable_credit",check(BASE|dict(payout_kind="closed_loop"))["blocks"])
    def test_expired(self): self.assertIn("closed_or_expired",check(BASE|dict(expires_at=NOW))["blocks"])
    def test_assignment(self): self.assertIn("assigned",check(BASE|dict(assigned=True))["blocks"])
    def test_fee(self): self.assertIn("positive_entry_fee",check(BASE|dict(entry_fee_cents=1))["blocks"])
    def test_unknown_fee(self): self.assertEqual(check(BASE|dict(entry_fee_cents=None))["eligibility"],"CONDITIONAL")
    def test_boolean_fee_invalid(self): self.assertEqual(check(BASE|dict(entry_fee_cents=False))["eligibility"],"CONDITIONAL")
    def test_unknown_ai(self): self.assertEqual(check(BASE|dict(ai_allowed=None))["eligibility"],"CONDITIONAL")
    def test_ai_no(self): self.assertEqual(check(BASE|dict(ai_allowed=False))["eligibility"],"BLOCKED")
    def test_stale(self): self.assertIn("stale_official_observation",check(BASE|dict(observed_at="2026-12-16T00:00:00Z"))["unknowns"])
    def test_future(self): self.assertEqual(check(BASE|dict(observed_at="2027-12-16T00:00:00Z"))["eligibility"],"CONDITIONAL")
    def test_tied_conflict(self): self.assertEqual(check(BASE,BASE|dict(status="closed"))["eligibility"],"CONDITIONAL")
    def test_escrow_not_payment(self): self.assertEqual(check(BASE|dict(funding="escrow_observed"))["payment_state"],"NO_PAYMENT")
    def test_unverified_paid(self): self.assertEqual(check(BASE,payments=[PAY|dict(independently_reviewed=False)])["payment_state"],"UNVERIFIED_PAYMENT")
    def test_credit_not_cash(self): self.assertEqual(check(BASE,payments=[PAY|dict(payout_kind="closed_loop")])["payment_state"],"UNVERIFIED_PAYMENT")
    def test_settled_dedup(self): self.assertEqual(check(BASE,payments=[PAY,PAY])["settled_cents_by_currency"],{"EUR":2500})
    def test_conflicting_payment(self): self.assertEqual(check(BASE,payments=[PAY,PAY|dict(amount_cents=1)])["settled_cents_by_currency"],{})
    def test_payment_reused_across_listings(self):
        rows=audit([BASE,BASE|dict(listing_id="B")],[PAY,PAY|dict(listing_id="B")],NOW)
        self.assertTrue(all(not r["settled_cents_by_currency"] for r in rows))
    def test_order_and_no_mutation(self):
        rows=[BASE,BASE|dict(authority="aggregator",status="closed")]
        old=copy.deepcopy(rows)
        self.assertEqual(audit(rows,[PAY],NOW),audit(list(reversed(rows)),[PAY],NOW))
        self.assertEqual(rows,old)
if __name__=="__main__": unittest.main()
