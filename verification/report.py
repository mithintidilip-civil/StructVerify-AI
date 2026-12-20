"""Verification receipt generator and JSON export for StructVerify AI."""

from datetime import datetime
import json
from typing import Dict, Any, List


def generate_verification_receipt(
    problem_text: str,
    ai_answer_text: str,
    claims_adjudication: List[Dict[str, Any]],
    solver_version: str = "Deterministic-Mechanics-2.4"
) -> Dict[str, Any]:
    supported = sum(1 for c in claims_adjudication if c.get("verdict") == "SUPPORTED")
    contradicted = sum(1 for c in claims_adjudication if c.get("verdict") == "CONTRADICTED")
    unverifiable = sum(1 for c in claims_adjudication if c.get("verdict") == "UNVERIFIABLE")

    receipt = {
        "receipt_id": f"SV-REC-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}",
        "timestamp_utc": datetime.utcnow().isoformat() + "Z",
        "system": "StructVerify AI — Independent Structural Engineering Watchdog",
        "author_attribution": "Made By Mithinti Dilip",
        "original_problem": problem_text,
        "ai_answer": ai_answer_text,
        "solver_engine": solver_version,
        "summary": {
            "total_claims": len(claims_adjudication),
            "supported": supported,
            "contradicted": contradicted,
            "unverifiable": unverifiable,
            "overall_accuracy_rate_pct": (supported / len(claims_adjudication) * 100.0) if claims_adjudication else 0.0
        },
        "claims": claims_adjudication,
        "disclaimer": "Educational engineering evaluation tool. Not a substitute for a licensed professional engineer (P.E.)."
    }
    return receipt

