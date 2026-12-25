from typing import Literal
import pytest
from pydantic import BaseModel, ConfigDict, ValidationError


class Proposal(BaseModel):
    model_config = ConfigDict(extra="forbid")
    priority: Literal["low", "high"]


def parse_proposal(raw):
    try:
        return Proposal.model_validate(raw).priority
    except ValidationError:
        return None  # abstain / review


def evaluate(labels, raw_predictions):
    if not labels or len(labels) != len(raw_predictions):
        raise ValueError("aligned nonempty examples required")
    if any(label not in ("low", "high") for label in labels):
        raise ValueError("invalid reference label")
    predicted = [parse_proposal(raw) for raw in raw_predictions]
    tp = sum(a == "high" and p == "high" for a, p in zip(labels, predicted))
    positives = predicted.count("high")
    actual_positives = labels.count("high")
    return {
        "accuracy": sum(a == p for a, p in zip(labels, predicted)) / len(labels),
        "precision_high": tp / positives if positives else None,
        "recall_high": tp / actual_positives if actual_positives else None,
        "coverage": sum(p is not None for p in predicted) / len(labels),
    }


def test_schema_invalid_requires_review():
    assert parse_proposal({"priority": "urgent"}) is None
    assert parse_proposal({"priority": "low", "unexpected": True}) is None


def test_valid_schema_not_necessarily_correct():
    assert parse_proposal({"priority": "low"}) == "low"
    assert evaluate(["high"], [{"priority": "low"}])["accuracy"] == 0


def test_golden_dataset():
    labels = ["high", "high", "low", "low"]
    outputs = [{"priority": "high"}, {"priority": "unknown"},
               {"priority": "high"}, {"priority": "low"}]
    assert evaluate(labels, outputs) == {
        "accuracy": 0.5, "precision_high": 0.5,
        "recall_high": 0.5, "coverage": 0.75,
    }


def test_undefined_precision():
    assert evaluate(["high"], [{"priority": "low"}])["precision_high"] is None


def test_alignment():
    with pytest.raises(ValueError, match="aligned"):
        evaluate(["high"], [])
