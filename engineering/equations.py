"""Closed-form analytical equations for all structural elements."""

import math
from typing import Dict, Any, Tuple, List


# --- 1. BEAM MECHANICS ---
def solve_simply_supported_udl(span: float, w: float) -> Dict[str, Any]:
    ra = w * span / 2.0
    rb = ra
    v_max = ra
    m_max = (w * span**2) / 8.0
    return {
        "reaction_left": ra,
        "reaction_right": rb,
        "maximum_shear": v_max,
        "maximum_bending_moment": m_max,
        "shear_equation": "V(x) = RA - w*x",
        "moment_equation": "M(x) = RA*x - w*x^2/2",
        "governing_moment_formula": "w·L² / 8",
        "units": {"force": "kN", "moment": "kN*m", "length": "m"}
    }


def solve_simply_supported_point_load(span: float, p: float) -> Dict[str, Any]:
    ra = p / 2.0
    rb = ra
    v_max = p / 2.0
    m_max = (p * span) / 4.0
    return {
        "reaction_left": ra,
        "reaction_right": rb,
        "maximum_shear": v_max,
        "maximum_bending_moment": m_max,
        "shear_equation": "V(x) = +P/2 (x < L/2), -P/2 (x > L/2)",
        "moment_equation": "M(x) = (P/2)*x (x <= L/2)",
        "governing_moment_formula": "P·L / 4",
        "units": {"force": "kN", "moment": "kN*m", "length": "m"}
    }


def solve_cantilever_udl(span: float, w: float) -> Dict[str, Any]:
    r = w * span
    v_max = r
    m_max = (w * span**2) / 2.0
    return {
        "reaction_fixed": r,
        "maximum_shear": v_max,
        "maximum_bending_moment": m_max,
        "governing_moment_formula": "w·L² / 2",
        "units": {"force": "kN", "moment": "kN*m", "length": "m"}
    }


def solve_cantilever_point_load(span: float, p: float) -> Dict[str, Any]:
    r = p
    v_max = p
    m_max = p * span
    return {
        "reaction_fixed": r,
        "maximum_shear": v_max,
        "maximum_bending_moment": m_max,
        "governing_moment_formula": "P·L",
        "units": {"force": "kN", "moment": "kN*m", "length": "m"}
    }


# --- 2. COLUMN MECHANICS ---
K_FACTORS = {
    "fixed_fixed": 0.50,
    "fixed_pinned": 0.70,
    "pinned_pinned": 1.00,
    "fixed_free": 2.00
}

def solve_column_buckling(length: float, r_mm: float, condition: str = "pinned_pinned", e_gpa: float = 200.0, i_mm4: float = 3.2e6) -> Dict[str, Any]:
    k = K_FACTORS.get(condition, 1.0)
    r_m = r_mm / 1000.0
    lambda_val = (k * length) / r_m
    e_kpa = e_gpa * 1e6 # kN/m2
    i_m4 = i_mm4 * 1e-12
    p_cr = (math.pi**2 * e_kpa * i_m4) / (k * length)**2 # kN
    sigma_cr_mpa = (math.pi**2 * (e_gpa * 1000.0)) / (lambda_val**2) # MPa
    return {
        "k_factor": k,
        "slenderness_ratio": lambda_val,
        "critical_buckling_load": p_cr,
        "critical_stress_mpa": sigma_cr_mpa,
        "classification": "Slender" if lambda_val > 100 else ("Intermediate" if lambda_val > 50 else "Short")
    }


# --- 3. SLAB MECHANICS ---
def solve_slab_classification(lx: float, ly: float, q: float) -> Dict[str, Any]:
    short_span = min(lx, ly)
    long_span = max(lx, ly)
    ratio = long_span / short_span
    is_two_way = ratio <= 2.0
    if is_two_way:
        # Approximate short-span moment under two-way action
        alpha_sx = (ratio**4) / (1.0 + ratio**4) * (1.0 / 8.0)
        m_short = alpha_sx * q * (short_span**2)
    else:
        m_short = (q * short_span**2) / 8.0
    return {
        "aspect_ratio": ratio,
        "slab_type": "Two-Way Slab" if is_two_way else "One-Way Slab",
        "short_span_moment": m_short,
        "is_two_way": is_two_way
    }


# --- 4. FRAME MECHANICS ---
def solve_portal_frame_sway(h: float, l: float, lateral_force: float) -> Dict[str, Any]:
    v_col = lateral_force / 2.0
    m_knee = v_col * (h / 2.0)
    # Drift estimate in mm assuming typical steel section
    drift_mm = (lateral_force * (h**3)) / (12 * 210 * 8.5)
    return {
        "column_base_shear": v_col,
        "knee_moment": m_knee,
        "lateral_drift_mm": drift_mm,
        "drift_ratio": drift_mm / (h * 1000.0),
        "serviceability_pass": (drift_mm / (h * 1000.0)) <= (1.0 / 400.0)
    }


# --- 5. FOUNDATION MECHANICS ---
def solve_pad_foundation(b: float, p: float, qu: float) -> Dict[str, Any]:
    area = b * b
    q_contact = p / area
    fos = qu / q_contact if q_contact > 0 else 999.0
    return {
        "bearing_area": area,
        "contact_pressure_kpa": q_contact,
        "factor_of_safety": fos,
        "is_safe": fos >= 3.0
    }


# --- 6. CONNECTION MECHANICS ---
BOLT_AREAS = {16: 157.0, 20: 245.0, 24: 353.0, 30: 561.0}

def solve_bolted_connection(d_mm: int, n_bolts: int = 4, fub_mpa: float = 800.0) -> Dict[str, Any]:
    as_mm2 = BOLT_AREAS.get(d_mm, 245.0)
    gamma_m2 = 1.25
    fv_rd = (0.6 * fub_mpa * as_mm2) / gamma_m2 / 1000.0 # kN
    ft_rd = (0.9 * fub_mpa * as_mm2) / gamma_m2 / 1000.0 # kN
    return {
        "bolt_shear_capacity_kn": fv_rd,
        "bolt_tension_capacity_kn": ft_rd,
        "total_group_shear_kn": fv_rd * n_bolts
    }

