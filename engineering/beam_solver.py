"""Deterministic beam and structural element solver for StructVerify AI."""

from typing import Dict, Any, List, Optional
import numpy as np
from .equations import (
    solve_simply_supported_udl,
    solve_simply_supported_point_load,
    solve_cantilever_udl,
    solve_cantilever_point_load,
    solve_column_buckling,
    solve_slab_classification,
    solve_portal_frame_sway,
    solve_pad_foundation,
    solve_bolted_connection
)


class DeterministicBeamSolver:
    """Computes exact reference values and coordinate curves for supported beams."""

    def __init__(self, n_points: int = 101):
        self.n_points = n_points

    def solve(self, beam_type: str, load_type: str, span: float, load: float) -> Dict[str, Any]:
        if span <= 0:
            raise ValueError(f"Span must be positive, got {span}")
        if load <= 0:
            raise ValueError(f"Load must be positive, got {load}")

        x = np.linspace(0, span, self.n_points)

        if beam_type == "simply_supported":
            if load_type == "full_span_udl":
                res = solve_simply_supported_udl(span, load)
                v_x = res["reaction_left"] - load * x
                m_x = res["reaction_left"] * x - 0.5 * load * (x**2)
            elif load_type == "central_point_load":
                res = solve_simply_supported_point_load(span, load)
                half = span / 2.0
                v_x = np.where(x < half, res["reaction_left"], -res["reaction_right"])
                m_x = np.where(x <= half, res["reaction_left"] * x, res["reaction_right"] * (span - x))
            else:
                raise ValueError(f"Unsupported load type {load_type} for simply supported beam")

        elif beam_type == "cantilever":
            if load_type == "full_span_udl":
                res = solve_cantilever_udl(span, load)
                v_x = load * (span - x)
                m_x = -0.5 * load * ((span - x)**2)
            elif load_type == "free_end_point_load":
                res = solve_cantilever_point_load(span, load)
                v_x = np.full_like(x, load)
                m_x = -load * (span - x)
            else:
                raise ValueError(f"Unsupported load type {load_type} for cantilever beam")
        else:
            raise ValueError(f"Unsupported beam type: {beam_type}")

        res["x_coordinates"] = x.tolist()
        res["shear_values"] = v_x.tolist()
        res["moment_values"] = m_x.tolist()
        return res

