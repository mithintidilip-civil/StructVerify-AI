"""Unit conversions and dimensional verification for StructVerify AI."""

from typing import Tuple

FORCE_UNITS = {"N": 1.0, "kN": 1000.0, "MN": 1e6}
LENGTH_UNITS = {"mm": 0.001, "cm": 0.01, "m": 1.0}
MOMENT_UNITS = {"N*m": 1.0, "N*mm": 0.001, "kN*m": 1000.0, "kN*mm": 1.0}
DIST_LOAD_UNITS = {"N/m": 1.0, "N/mm": 1000.0, "kN/m": 1000.0}
PRESSURE_UNITS = {"Pa": 1.0, "kPa": 1000.0, "MPa": 1e6, "N/mm2": 1e6}


def normalize_force(val: float, unit: str) -> float:
    """Normalize force to kN."""
    u = unit.strip()
    if u in FORCE_UNITS:
        return (val * FORCE_UNITS[u]) / 1000.0
    return val


def normalize_length(val: float, unit: str) -> float:
    """Normalize length to meters."""
    u = unit.strip().lower()
    if u in LENGTH_UNITS:
        return val * LENGTH_UNITS[u]
    return val


def normalize_moment(val: float, unit: str) -> float:
    """Normalize moment to kN*m."""
    u = unit.strip().replace("·", "*").replace(".", "*")
    if u in MOMENT_UNITS:
        return (val * MOMENT_UNITS[u]) / 1000.0
    return val


def normalize_dist_load(val: float, unit: str) -> float:
    """Normalize distributed load to kN/m."""
    u = unit.strip()
    if u in DIST_LOAD_UNITS:
        return (val * DIST_LOAD_UNITS[u]) / 1000.0
    return val


def normalize_pressure(val: float, unit: str) -> float:
    """Normalize stress/pressure to kPa."""
    u = unit.strip()
    if u in PRESSURE_UNITS:
        return (val * PRESSURE_UNITS[u]) / 1000.0
    return val

