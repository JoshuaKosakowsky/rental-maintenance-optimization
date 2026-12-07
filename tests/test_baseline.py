"""Verify the rental maintenance greedy benchmark."""

import pytest

from rental_maintenance.baseline import solve_greedy
from rental_maintenance.model import ModelInputs, solve_model


def example_inputs():
    """Create a small repair assignment problem."""

    return ModelInputs(
        hours={
            "J1": 2,
            "J2": 3,
            "J3": 1,
        },
        quotes={
            ("J1", "A"): 40,
            ("J1", "B"): 55,
            ("J2", "A"): 75,
            ("J3", "A"): 35,
            ("J3", "B"): 25,
        },
        regular_hours={
            "A": 4,
            "B": 4,
        },
        max_overtime={
            "A": 0,
            "B": 0,
        },
        overtime_surcharge={
            "A": 20,
            "B": 25,
        },
        can_defer={
            "J1": False,
            "J2": False,
            "J3": False,
        },
        deferral_penalty={
            "J1": 0,
            "J2": 0,
            "J3": 0,
        },
    )


def test_greedy_feasible_assignment():
    """Verify a feasible greedy assignment."""

    inputs = example_inputs()

    inputs.regular_hours["A"] = 5

    priorities = {
        "J1": 1,
        "J2": 1,
        "J3": 1,
    }

    results = solve_greedy(inputs, priorities)

    assert results["status"] == "GREEDY_FEASIBLE"
    assert results["has_solution"] is True

    assert results["assignments"] == [
        ("J1", "A"),
        ("J2", "A"),
        ("J3", "B"),
    ]

    assert results["objective"] == pytest.approx(140)
    assert results["completed_jobs"] == 3
    assert results["deferred_count"] == 0

    assert results["unassigned_jobs"] == []


def test_greedy_failure():
    """Verify that greedy failure does not imply model infeasibility."""

    inputs = example_inputs()

    priorities = {
        "J1": 1,
        "J2": 1,
        "J3": 1,
    }

    greedy = solve_greedy(inputs, priorities)
    optimized = solve_model(inputs)

    assert greedy["status"] == "GREEDY_FAILED"
    assert greedy["has_solution"] is False
    assert greedy["failed_job"] == "J2"
    assert greedy["objective"] is None

    # Verify failure diagnostics
    assert greedy["unassigned_jobs"] == ["J2", "J3"]
    assert greedy["partial_assignments"] == [("J1", "A")]
    assert greedy["partial_deferred_jobs"] == []

    # Partial work must not be reported as a feasible solution
    assert greedy["assignments"] == []
    assert greedy["deferred_jobs"] == []

    assert optimized["status"] == "OPTIMAL"
    assert optimized["objective"] == pytest.approx(155)


def test_greedy_failure_after_deferral():
    """Distinguish intentional deferrals from unassigned jobs."""

    inputs = example_inputs()

    # Allow J1 to be intentionally deferred
    inputs.can_defer["J1"] = True
    inputs.deferral_penalty["J1"] = 10

    # Prevent the mandatory J2 repair from being assigned
    inputs.regular_hours["A"] = 2

    priorities = {
        "J1": 2,
        "J2": 2,
        "J3": 3,
    }

    results = solve_greedy(inputs, priorities)

    assert results["status"] == "GREEDY_FAILED"
    assert results["has_solution"] is False
    assert results["objective"] is None

    assert results["failed_job"] == "J2"
    assert results["unassigned_jobs"] == ["J2", "J3"]
    assert results["partial_deferred_jobs"] == ["J1"]
    assert results["partial_assignments"] == []

    assert results["assignments"] == []
    assert results["deferred_jobs"] == []


def test_priority_order():
    """Verify that higher-priority jobs are processed first."""

    inputs = example_inputs()

    priorities = {
        "J1": 2,
        "J2": 1,
        "J3": 3,
    }

    results = solve_greedy(inputs, priorities)

    assert results["has_solution"] is True

    assert results["assignments"] == [
        ("J2", "A"),
        ("J1", "B"),
        ("J3", "B"),
    ]

    assert results["objective"] == pytest.approx(155)


def test_contractor_tie():
    """Verify alphabetical contractor tie-breaking."""

    inputs = example_inputs()

    inputs.regular_hours["A"] = 6
    inputs.quotes["J1", "B"] = 40

    priorities = {
        "J1": 1,
        "J2": 1,
        "J3": 1,
    }

    results = solve_greedy(inputs, priorities)

    assert results["assignments"][0] == ("J1", "A")


def test_incremental_overtime():
    """Verify incremental overtime affects contractor selection."""

    inputs = example_inputs()

    inputs.regular_hours["A"] = 3
    inputs.max_overtime["A"] = 2

    priorities = {
        "J1": 1,
        "J2": 1,
        "J3": 1,
    }

    results = solve_greedy(inputs, priorities)

    assert results["has_solution"] is True
    assert results["assigned_hours"]["A"] == pytest.approx(5)
    assert results["overtime_hours"]["A"] == pytest.approx(2)

    assert results["repair_cost"] == pytest.approx(140)
    assert results["overtime_cost"] == pytest.approx(40)
    assert results["objective"] == pytest.approx(180)


def test_overtime_cost_changes_assignment():
    """Verify that overtime can make a higher quote cheaper."""

    inputs = example_inputs()

    inputs.regular_hours["A"] = 1
    inputs.max_overtime["A"] = 4

    priorities = {
        "J1": 1,
        "J2": 1,
        "J3": 1,
    }

    results = solve_greedy(inputs, priorities)

    # A: $40 quote + $20 overtime = $60
    # B: $55 quote with no overtime
    assert results["assignments"][0] == ("J1", "B")


def test_optional_job_deferred():
    """Verify deferral when the penalty is cheaper."""

    inputs = example_inputs()

    inputs.regular_hours["A"] = 5
    inputs.can_defer["J3"] = True
    inputs.deferral_penalty["J3"] = 10

    priorities = {
        "J1": 1,
        "J2": 1,
        "J3": 3,
    }

    results = solve_greedy(inputs, priorities)

    assert results["has_solution"] is True
    assert results["deferred_jobs"] == ["J3"]

    assert results["repair_cost"] == pytest.approx(115)
    assert results["deferral_cost"] == pytest.approx(10)
    assert results["cash_expenses"] == pytest.approx(115)
    assert results["objective"] == pytest.approx(125)


def test_equal_deferral_cost():
    """Verify that a repair is completed when costs are equal."""

    inputs = example_inputs()

    inputs.regular_hours["A"] = 5
    inputs.can_defer["J3"] = True
    inputs.deferral_penalty["J3"] = 25

    priorities = {
        "J1": 1,
        "J2": 1,
        "J3": 3,
    }

    results = solve_greedy(inputs, priorities)

    assert ("J3", "B") in results["assignments"]
    assert results["deferred_jobs"] == []


def test_optional_job_without_capacity():
    """Verify deferral when no eligible contractor has capacity."""

    inputs = example_inputs()

    inputs.regular_hours["A"] = 5
    inputs.regular_hours["B"] = 0

    inputs.can_defer["J3"] = True
    inputs.deferral_penalty["J3"] = 100

    priorities = {
        "J1": 1,
        "J2": 1,
        "J3": 3,
    }

    results = solve_greedy(inputs, priorities)

    assert results["has_solution"] is True
    assert results["deferred_jobs"] == ["J3"]
    assert results["objective"] == pytest.approx(215)


def test_invalid_priority():
    """Reject unsupported repair priorities."""

    inputs = example_inputs()

    priorities = {
        "J1": 0,
        "J2": 1,
        "J3": 1,
    }

    with pytest.raises(ValueError, match="Invalid priority"):
        solve_greedy(inputs, priorities)
