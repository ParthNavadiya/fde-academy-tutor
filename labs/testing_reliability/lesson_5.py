from unittest.mock import Mock


class Adviser:
    def risk(self, invoice_id, amount_cents):
        raise NotImplementedError


class ReviewStore:
    def save_review(self, invoice_id, amount_cents, risk):
        raise NotImplementedError


class ReviewNotifier:
    def notify_reviewer(self, receipt):
        raise NotImplementedError


def review_invoice(invoice_id, amount_cents, adviser, store, notifier):
    if not isinstance(invoice_id, str) or not invoice_id.strip():
        raise ValueError("invoice ID required")
    if type(amount_cents) is not int or amount_cents < 0:
        raise ValueError("invalid amount")
    try:
        proposal = adviser.risk(invoice_id, amount_cents)
    except TimeoutError:
        return {"status": "review_required", "reason": "provider_timeout"}
    if (not isinstance(proposal, dict) or set(proposal) != {"risk"}
            or proposal["risk"] not in ("low", "high")):
        return {"status": "review_required", "reason": "invalid_proposal"}
    risk = proposal["risk"]
    receipt = store.save_review(invoice_id, amount_cents, risk)
    notifier.notify_reviewer(receipt)
    # The AI can recommend risk, but never authorizes payment.
    return {"status": "human_review", "receipt": receipt}


def doubles():
    adviser = Mock(spec_set=Adviser)
    store = Mock(spec_set=ReviewStore)
    notifier = Mock(spec_set=ReviewNotifier)
    adviser.risk.return_value = {"risk": "low"}
    store.save_review.return_value = "review-1"
    return adviser, store, notifier


def test_valid_proposal():
    adviser, store, notifier = doubles()
    assert review_invoice("INV-1", 5000, adviser, store, notifier) == {
        "status": "human_review", "receipt": "review-1"
    }
    adviser.risk.assert_called_once_with("INV-1", 5000)
    store.save_review.assert_called_once_with("INV-1", 5000, "low")
    notifier.notify_reviewer.assert_called_once_with("review-1")


def test_timeout_has_no_effects():
    adviser, store, notifier = doubles()
    adviser.risk.side_effect = TimeoutError("offline")
    assert review_invoice("INV-1", 5000, adviser, store, notifier) == {
        "status": "review_required", "reason": "provider_timeout"
    }
    store.save_review.assert_not_called()
    notifier.notify_reviewer.assert_not_called()


def test_invalid_proposal_has_no_effects():
    adviser, store, notifier = doubles()
    adviser.risk.return_value = {"risk": "low", "authorize_payment": True}
    assert review_invoice("INV-1", 5000, adviser, store, notifier) == {
        "status": "review_required", "reason": "invalid_proposal"
    }
    store.save_review.assert_not_called()
    notifier.notify_reviewer.assert_not_called()


def test_storage_failure_skips_notification():
    adviser, store, notifier = doubles()
    store.save_review.side_effect = OSError("storage unavailable")
    try:
        review_invoice("INV-1", 5000, adviser, store, notifier)
    except OSError as error:
        assert str(error) == "storage unavailable"
    else:
        raise AssertionError("expected storage error")
    store.save_review.assert_called_once_with("INV-1", 5000, "low")
    notifier.notify_reviewer.assert_not_called()


if __name__ == "__main__":
    for test in (test_valid_proposal, test_timeout_has_no_effects,
                 test_invalid_proposal_has_no_effects,
                 test_storage_failure_skips_notification):
        test()
        print(f"PASS {test.__name__}")
    print("4 tests passed; zero real payments or notifications")
