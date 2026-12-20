"""Claim extraction module for StructVerify AI.
Performs LLM-based parameter & claim extraction using Groq/OpenAI-compatible API,
with automatic fallback to deterministic regex mechanics parsing.
"""

import os
import re
import json
from typing import Dict, Any, List, Optional
import requests

from env_vault import load_secure_env


class StructuralExtractor:
    """Extracts structural givens and claims from engineering problem statements and solutions."""

    def __init__(self):
        # Load API key and config from OS environment or DPAPI-encrypted .env.enc
        cfg = load_secure_env()
        self.api_key = cfg.get("OPENAI_API_KEY") or cfg.get("GROQ_API_KEY")
        self.base_url = cfg.get("OPENAI_BASE_URL", "https://api.groq.com/openai/v1")
        self.model_name = cfg.get("MODEL_NAME", "qwen/qwen3.8-27b")

        if not self.base_url.startswith("https://"):
            self.base_url = "https://api.groq.com/openai/v1"

        # Ignore placeholder template values
        if self.api_key in ("gsk_your_groq_api_key_here", "YOUR_GROQ_API_KEY_HERE"):
            self.api_key = None

    def extract(self, problem_text: str, ai_answer_text: str) -> Dict[str, Any]:
        """Extract structural parameters and numerical claims.
        Uses LLM API if key is present, otherwise falls back to deterministic mechanics parser.
        """
        problem_text = (problem_text or "")[:8000]
        ai_answer_text = (ai_answer_text or "")[:8000]
        if self.api_key:
            try:
                llm_result = self._extract_with_llm(problem_text, ai_answer_text)
                if llm_result and "claims" in llm_result and len(llm_result["claims"]) > 0:
                    return llm_result
            except Exception as e:
                # Log and fallback gracefully without failing
                pass

        # Deterministic regex fallback
        return self._extract_deterministic(problem_text, ai_answer_text)

    def _extract_with_llm(self, problem_text: str, ai_answer_text: str) -> Optional[Dict[str, Any]]:
        """Call Groq / OpenAI-compatible API to parse parameters and claims."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        system_prompt = (
            "You are an expert structural engineering parameter extraction engine. "
            "Extract structural givens and AI numerical claims into strict JSON format with these exact keys:\n"
            "- element_type: string ('beam', 'column', 'slab', 'frame', 'foundation', 'connection')\n"
            "- beam_type: string ('simply_supported' or 'cantilever')\n"
            "- load_type: string ('full_span_udl', 'central_point_load', or 'free_end_point_load')\n"
            "- span_m: number or null if missing\n"
            "- load_magnitude: number or null if missing\n"
            "- load_unit: string ('kN/m', 'kN', 'N/m', 'N')\n"
            "- claims: list of objects with {\"quantity\": string, \"value\": number, \"unit\": string, \"original_text\": string}\n"
            "- missing_information: list of strings (e.g. ['span_length_m'] if span is missing)\n"
            "Return valid JSON only. Never calculate or verify numbers yourself."
        )

        user_content = (
            f"--- PROBLEM STATEMENT ---\n{problem_text}\n\n"
            f"--- AI-GENERATED SOLUTION ---\n{ai_answer_text}"
        )

        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            "temperature": 0.1,
            "response_format": {"type": "json_object"}
        }

        url = f"{self.base_url.rstrip('/')}/chat/completions"
        resp = requests.post(url, headers=headers, json=payload, timeout=8)
        if resp.status_code == 200:
            content = resp.json()["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            # Ensure required schema structure
            if "claims" in parsed and isinstance(parsed["claims"], list):
                return parsed
        return None

    def _extract_deterministic(self, problem_text: str, ai_answer_text: str) -> Dict[str, Any]:
        """Closed-form deterministic parser for structural problems."""
        p = problem_text.lower()
        a = ai_answer_text.lower()

        # 1. Detect element type
        element_type = "beam"
        if "column" in p or "buckling" in p or "slenderness" in p:
            element_type = "column"
        elif "slab" in p or "punching" in p:
            element_type = "slab"
        elif "portal frame" in p or "frame" in p or "story drift" in p:
            element_type = "frame"
        elif "footing" in p or "foundation" in p or "bearing capacity" in p:
            element_type = "foundation"
        elif "connection" in p or "bolt" in p or "weld" in p:
            element_type = "connection"

        # 2. Extract beam givens
        beam_type = "simply_supported"
        if "cantilever" in p:
            beam_type = "cantilever"

        load_type = "full_span_udl"
        if "point load" in p or "concentrated" in p:
            load_type = "free_end_point_load" if beam_type == "cantilever" else "central_point_load"

        # Regex extract span
        span_m = None
        span_match = re.search(r'(?:span|length|spans)\s*(?:of|=|is)?\s*([0-9]+(?:\.[0-9]+)?)\s*m\b', p)
        if span_match:
            span_m = float(span_match.group(1))

        # Regex extract load
        load_mag = None
        load_unit = "kN/m" if load_type == "full_span_udl" else "kN"
        load_match = re.search(r'(?:load|udl|w|p)\s*(?:of|=|is)?\s*([0-9]+(?:\.[0-9]+)?)\s*(kn/m|kn|n/m|n)\b', p)
        if load_match:
            load_mag = float(load_match.group(1))
            load_unit = load_match.group(2)

        # 3. Extract claims from AI answer
        claims: List[Dict[str, Any]] = []

        # Reactions
        r_matches = re.findall(r'(?:reaction|r[ab]?|r)\s*(?:is|=|of)?\s*([0-9]+(?:\.[0-9]+)?)\s*(kn|n)\b', a)
        if r_matches:
            for rm in r_matches[:2]:
                claims.append({
                    "quantity": "Reaction",
                    "value": float(rm[0]),
                    "unit": rm[1].upper(),
                    "original_text": f"Reaction claimed as {rm[0]} {rm[1]}"
                })

        # Maximum shear
        v_match = re.search(r'(?:maximum shear|shear force|max shear|vmax)\s*(?:is|=|of)?\s*([0-9]+(?:\.[0-9]+)?)\s*(kn|n)\b', a)
        if v_match:
            claims.append({
                "quantity": "Maximum Shear (|V|)",
                "value": float(v_match.group(1)),
                "unit": v_match.group(2).upper(),
                "original_text": f"Maximum shear claimed as {v_match.group(1)} {v_match.group(2)}"
            })

        # Maximum moment
        m_match = re.search(r'(?:maximum bending moment|bending moment|max moment|mmax|moment)\s*(?:is|=|of)?\s*([0-9]+(?:\.[0-9]+)?)\s*(kn\*m|kn-m|kn·m|knm|n\*m|nm)\b', a)
        if m_match:
            claims.append({
                "quantity": "Maximum Bending Moment (Mmax)",
                "value": float(m_match.group(1)),
                "unit": "kN*m",
                "original_text": f"Maximum moment claimed as {m_match.group(1)} kN*m"
            })

        # Slenderness
        lambda_match = re.search(r'(?:slenderness ratio|lambda)\s*(?:is|=|of)?\s*([0-9]+(?:\.[0-9]+)?)\b', a)
        if lambda_match:
            claims.append({
                "quantity": "Slenderness Ratio (λ)",
                "value": float(lambda_match.group(1)),
                "unit": "-",
                "original_text": f"Slenderness claimed as {lambda_match.group(1)}"
            })

        # Factor of Safety
        fos_match = re.search(r'(?:factor of safety|fos)\s*(?:is|=|of)?\s*([0-9]+(?:\.[0-9]+)?)\b', a)
        if fos_match:
            claims.append({
                "quantity": "Factor of Safety (FoS)",
                "value": float(fos_match.group(1)),
                "unit": "-",
                "original_text": f"FoS claimed as {fos_match.group(1)}"
            })

        missing_info = []
        if span_m is None and element_type == "beam":
            missing_info.append("span_length_m")
        if load_mag is None and element_type == "beam":
            missing_info.append("load_magnitude")

        return {
            "element_type": element_type,
            "beam_type": beam_type,
            "load_type": load_type,
            "span_m": span_m,
            "load_magnitude": load_mag,
            "load_unit": load_unit,
            "claims": claims,
            "missing_information": missing_info
        }
