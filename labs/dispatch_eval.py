"""Fixture-only practice for dispatch baselines and evaluation."""

import unittest
from dataclasses import dataclass
from typing import Literal, Optional, Union

Impact = Literal["blocked", "degraded", "none", "unknown"]
Workaround = Literal["available", "none", "unknown"]
Label = Literal["urgent", "high", "review", "medium", "low"]


@dataclass(frozen=True)
class TicketFacts:
    impact: Impact
    workaround: Workaround
    minutes_until_deadline: Optional[int]


def classify(facts: TicketFacts) -> Label:
    if facts.impact == "blocked" and facts.workaround == "none":
        minutes = facts.minutes_until_deadline
        return "urgent" if minutes is not None and minutes <= 120 else "high"

    if facts.impact == "unknown" or (
        facts.impact == "blocked" and facts.workaround == "unknown"
    ):
        return "review"

    return "low" if facts.impact == "none" else "medium"


def evaluate(pairs: list[tuple[Label, Label]]) -> dict[str, Optional[Union[int, float]]]:
    correct = sum(expected == predicted for expected, predicted in pairs)
    urgent = sum(expected == "urgent" for expected, _ in pairs)
    predicted_urgent = sum(predicted == "urgent" for _, predicted in pairs)
    hits = sum(expected == predicted == "urgent" for expected, predicted in pairs)

    return {
        "cases": len(pairs),
        "accuracy": correct / len(pairs) if pairs else None,
        "urgent_recall": hits / urgent if urgent else None,
        "urgent_precision": hits / predicted_urgent if predicted_urgent else None,
        "urgent_misses": urgent - hits,
        "sent_to_review": sum(predicted == "review" for _, predicted in pairs),
    }


class PracticeTests(unittest.TestCase):
    def test_urgency_boundary(self):
        self.assertEqual(classify(TicketFacts("blocked", "none", 120)), "urgent")
        self.assertEqual(classify(TicketFacts("blocked", "none", 121)), "high")

    def test_unknown_workaround(self):
        self.assertEqual(classify(TicketFacts("blocked", "unknown", 60)), "review")

    def test_workaround_and_no_impact(self):
        self.assertEqual(classify(TicketFacts("blocked", "available", 60)), "medium")
        self.assertEqual(classify(TicketFacts("none", "unknown", None)), "low")

    def test_missed_urgent_counts_against_recall(self):
        result = evaluate([("urgent", "urgent"), ("urgent", "review"), ("low", "low")])
        self.assertEqual(result["urgent_recall"], 0.5)
        self.assertEqual(result["urgent_precision"], 1.0)
        self.assertEqual(result["urgent_misses"], 1)
        self.assertEqual(result["sent_to_review"], 1)

    def test_empty_denominators_are_unavailable(self):
        self.assertIsNone(evaluate([])["accuracy"])
        self.assertIsNone(evaluate([("low", "low")])["urgent_recall"])


if __name__ == "__main__":
    examples = [
        ("urgent", classify(TicketFacts("blocked", "none", 90))),
        ("urgent", classify(TicketFacts("blocked", "unknown", 60))),
        ("low", classify(TicketFacts("none", "unknown", None))),
    ]
    print("Synthetic practice run:", evaluate(examples))
