"""Verdict definitions and verification comparator for StructVerify AI."""

from enum import Enum
from typing import Dict, Any, List, Optional
import math


class Verdict(str, Enum):
    SUPPORTED = "SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    UNVERIFIABLE = "UNVERIFIABLE"


class ClaimComparator:
    """Compares extracted claims against independently verified mechanics truth."""

    def __init__(self, relative_tolerance: float = 0.01, numerical_floor: float = 0.001):
        self.relative_tolerance = relative_tolerance
        self.numerical_floor = numerical_floor

    def compare_claim(self, claimed_val: Any, verified_val: Any, quantity: str) -> Dict[str, Any]:
        if verified_val is None or verified_val == "UNVERIFIABLE":
            return {
                "verdict": Verdict.UNVERIFIABLE,
                "claimed": claimed_val,
                "verified": "UNVERIFIABLE",
                "abs_error": None,
                "rel_error_pct": None,
                "explanation": f"Claimed {quantity} is unverifiable due to missing or unsupported input givens."
            }

        try:
            c = float(claimed_val)
            v = float(verified_val)
        except (ValueError, TypeError):
            # Text comparison
            match = str(claimed_val).strip().lower() == str(verified_val).strip().lower()
            return {
                "verdict": Verdict.SUPPORTED if match else Verdict.CONTRADICTED,
                "claimed": claimed_val,
                "verified": verified_val,
                "abs_error": None,
                "rel_error_pct": 0.0 if match else 100.0,
                "explanation": "Claim matches engineering classification." if match else "Claim contradicts verified structural classification."
            }

        abs_error = abs(c - v)
        denom = max(abs(v), self.numerical_floor)
        rel_error = abs_error / denom
        rel_error_pct = rel_error * 100.0

        if rel_error <= self.relative_tolerance:
            verdict = Verdict.SUPPORTED
            explanation = f"Claimed value ({c}) matches verified mechanics result ({v}) within {self.relative_tolerance*100:.1f}% tolerance."
        else:
            verdict = Verdict.CONTRADICTED
            explanation = (
                f"Discrepancy detected: AI claimed {c}, but independent mechanics proves {v} "
                f"(Δ = {rel_error_pct:+.2f}%). Exceeds allowable {self.relative_tolerance*100:.1f}% tolerance."
            )

        return {
            "verdict": verdict,
            "claimed": c,
            "verified": v,
            "abs_error": abs_error,
            "rel_error_pct": rel_error_pct,
            "explanation": explanation
        }

