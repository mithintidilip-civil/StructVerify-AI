"""Unit tests for verification logic and comparator."""

import pytest
from verification.comparator import ClaimComparator, Verdict


def test_supported_claim():
    comp = ClaimComparator(relative_tolerance=0.01)
    res = comp.compare_claim(claimed_val=45.0, verified_val=45.0, quantity="Bending Moment")
    assert res["verdict"] == Verdict.SUPPORTED
    assert res["rel_error_pct"] == 0.0


def test_contradicted_claim():
    comp = ClaimComparator(relative_tolerance=0.01)
    # AI claims 60, true is 45 (discrepancy = +33.3%)
    res = comp.compare_claim(claimed_val=60.0, verified_val=45.0, quantity="Bending Moment")
    assert res["verdict"] == Verdict.CONTRADICTED
    assert res["rel_error_pct"] == pytest.approx(33.33, rel=1e-2)


def test_unverifiable_claim():
    comp = ClaimComparator()
    res = comp.compare_claim(claimed_val=36.0, verified_val="UNVERIFIABLE", quantity="Bending Moment")
    assert res["verdict"] == Verdict.UNVERIFIABLE

