"""Unit tests for deterministic beam mechanics solver."""

import pytest
from engineering.beam_solver import DeterministicBeamSolver
from engineering.equations import (
    solve_simply_supported_udl,
    solve_simply_supported_point_load,
    solve_cantilever_udl,
    solve_cantilever_point_load
)


def test_simply_supported_udl():
    res = solve_simply_supported_udl(span=6.0, w=10.0)
    assert res["reaction_left"] == 30.0
    assert res["reaction_right"] == 30.0
    assert res["maximum_shear"] == 30.0
    assert res["maximum_bending_moment"] == 45.0


def test_simply_supported_point_load():
    res = solve_simply_supported_point_load(span=6.0, p=20.0)
    assert res["reaction_left"] == 10.0
    assert res["reaction_right"] == 10.0
    assert res["maximum_shear"] == 10.0
    assert res["maximum_bending_moment"] == 30.0


def test_cantilever_udl():
    res = solve_cantilever_udl(span=4.0, w=10.0)
    assert res["reaction_fixed"] == 40.0
    assert res["maximum_shear"] == 40.0
    assert res["maximum_bending_moment"] == 80.0


def test_cantilever_point_load():
    res = solve_cantilever_point_load(span=4.0, p=12.0)
    assert res["reaction_fixed"] == 12.0
    assert res["maximum_shear"] == 12.0
    assert res["maximum_bending_moment"] == 48.0


def test_solver_curves_and_discontinuities():
    solver = DeterministicBeamSolver(n_points=101)
    res = solver.solve("simply_supported", "central_point_load", 6.0, 20.0)
    assert len(res["x_coordinates"]) == 101
    assert len(res["shear_values"]) == 101
    assert len(res["moment_values"]) == 101
    assert max(res["moment_values"]) == pytest.approx(30.0, rel=1e-3)


def test_solver_invalid_span_raises():
    solver = DeterministicBeamSolver()
    with pytest.raises(ValueError):
        solver.solve("simply_supported", "full_span_udl", -6.0, 10.0)

