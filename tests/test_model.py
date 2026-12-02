"""Test the rental maintenance optimization model."""

import pytest
from gurobipy import GRB

from rental_maintenance.model import ModelInputs, build_model, solve_model


def example_inputs():
    """Create the independent three-job verification example."""

    # Parameters
    hours: dict[str, float] = {
        "J1": 2,
        "J2": 3,
        "J3": 1,
    }

    quotes: dict[tuple[str, str], float] = {
        ("J1", "A"): 40,
        ("J1", "B"): 55,
        ("J2", "A"): 75,
        ("J3", "A"): 35,
        ("J3", "B"): 25,
    }

    regular_hours: dict[str, float] = {
        "A": 4,
        "B": 4,
    }

    max_overtime: dict[str, float] = {
        "A": 0,
        "B": 0,
    }

    overtime_surcharge: dict[str, float] = {
        "A": 0,
        "B": 0,
    }

    can_defer: dict[str, bool] = {
        "J1": False,
        "J2": False,
        "J3": False,
    }

    deferral_penalty: dict[str, float] = {
        "J1": 0,
        "J2": 0,
        "J3": 0,
    }

    return ModelInputs(
        hours=hours,
        quotes=quotes,
        regular_hours=regular_hours,
        max_overtime=max_overtime,
        overtime_surcharge=overtime_surcharge,
        can_defer=can_defer,
        deferral_penalty=deferral_penalty,
    )


def test_original_example():
    """Verify the original optimal cost of $155."""

    inputs = example_inputs()

    model, x, y, z = build_model(inputs)

    # Solve model
    model.optimize()

    # Verify results
    assert model.Status == GRB.OPTIMAL
    assert model.ObjVal == pytest.approx(155)

    # Verify assignments
    assert x["J1", "B"].X == pytest.approx(1)
    assert x["J2", "A"].X == pytest.approx(1)
    assert x["J3", "B"].X == pytest.approx(1)

    # Verify no overtime or deferral
    assert sum(y[c].X for c in y) == pytest.approx(0)
    assert sum(z[j].X for j in z) == pytest.approx(0)

    model.dispose()


def test_tied_quote():
    """Verify the modified quote produces an optimal cost of $165."""

    inputs = example_inputs()

    # Modify quote
    inputs.quotes["J3", "B"] = 35

    model, x, y, z = build_model(inputs)

    # Solve model
    model.optimize()

    # Verify results
    assert model.Status == GRB.OPTIMAL
    assert model.ObjVal == pytest.approx(165)

    # Either contractor is acceptable for J3
    assert x["J1", "B"].X == pytest.approx(1)
    assert x["J2", "A"].X == pytest.approx(1)

    assert x["J3", "A"].X + x["J3", "B"].X == pytest.approx(1)

    model.dispose()


def test_reduced_capacity():
    """Verify that reducing Contractor A's capacity is infeasible."""

    inputs = example_inputs()

    # Modify capacity
    inputs.regular_hours["A"] = 2

    model, x, y, z = build_model(inputs)

    # Solve model
    model.optimize()

    # Verify infeasibility
    assert model.Status == GRB.INFEASIBLE
    assert model.SolCount == 0

    model.dispose()


def test_overtime_cost():
    """Verify overtime hours and additional costs."""

    # Parameters
    inputs = ModelInputs(
        hours={"J1": 5},
        quotes={("J1", "A"): 100},
        regular_hours={"A": 4},
        max_overtime={"A": 2},
        overtime_surcharge={"A": 20},
        can_defer={"J1": False},
        deferral_penalty={"J1": 0},
    )

    model, x, y, z = build_model(inputs)

    # Solve model
    model.optimize()

    # Verify results
    assert model.Status == GRB.OPTIMAL
    assert model.ObjVal == pytest.approx(120)

    assert x["J1", "A"].X == pytest.approx(1)
    assert y["A"].X == pytest.approx(1)
    assert z["J1"].X == pytest.approx(0)

    model.dispose()


def test_overtime_limit():
    """Verify that overtime cannot exceed its maximum limit."""

    # Parameters
    inputs = ModelInputs(
        hours={"J1": 7},
        quotes={("J1", "A"): 100},
        regular_hours={"A": 4},
        max_overtime={"A": 2},
        overtime_surcharge={"A": 20},
        can_defer={"J1": False},
        deferral_penalty={"J1": 0},
    )

    model, x, y, z = build_model(inputs)

    # Solve model
    model.optimize()

    # Verify infeasibility
    assert model.Status == GRB.INFEASIBLE
    assert model.SolCount == 0

    model.dispose()


def test_optional_repair_deferred():
    """Verify that an optional repair can be deferred."""

    # Parameters
    inputs = ModelInputs(
        hours={"J1": 2},
        quotes={("J1", "A"): 100},
        regular_hours={"A": 4},
        max_overtime={"A": 0},
        overtime_surcharge={"A": 0},
        can_defer={"J1": True},
        deferral_penalty={"J1": 30},
    )

    model, x, y, z = build_model(inputs)

    # Solve model
    model.optimize()

    # Verify results
    assert model.Status == GRB.OPTIMAL
    assert model.ObjVal == pytest.approx(30)

    assert x["J1", "A"].X == pytest.approx(0)
    assert z["J1"].X == pytest.approx(1)

    model.dispose()


def test_optional_repair_completed():
    """Verify that an optional repair is completed when cheaper."""

    # Parameters
    inputs = ModelInputs(
        hours={"J1": 2},
        quotes={("J1", "A"): 100},
        regular_hours={"A": 4},
        max_overtime={"A": 0},
        overtime_surcharge={"A": 0},
        can_defer={"J1": True},
        deferral_penalty={"J1": 150},
    )

    model, x, y, z = build_model(inputs)

    # Solve model
    model.optimize()

    # Verify results
    assert model.Status == GRB.OPTIMAL
    assert model.ObjVal == pytest.approx(100)

    assert x["J1", "A"].X == pytest.approx(1)
    assert z["J1"].X == pytest.approx(0)

    model.dispose()


def test_unavailable_contractor():
    """Verify that an unavailable contractor receives no jobs."""

    # Parameters
    inputs = ModelInputs(
        hours={"J1": 2},
        quotes={
            ("J1", "A"): 80,
            ("J1", "C"): 50,
        },
        regular_hours={"A": 4, "C": 0},
        max_overtime={"A": 0, "C": 0},
        overtime_surcharge={"A": 0, "C": 25},
        can_defer={"J1": False},
        deferral_penalty={"J1": 0},
    )

    model, x, y, z = build_model(inputs)

    # Solve model
    model.optimize()

    # Verify results
    assert model.Status == GRB.OPTIMAL
    assert model.ObjVal == pytest.approx(80)

    assert x["J1", "A"].X == pytest.approx(1)
    assert x["J1", "C"].X == pytest.approx(0)

    model.dispose()


def test_solution_extraction():
    """Verify the extracted solution and calculated objective."""

    inputs = example_inputs()

    # Solve model
    results = solve_model(inputs)

    # Verify solver results
    assert results["status"] == "OPTIMAL"
    assert results["has_solution"] is True
    assert results["objective"] == pytest.approx(155)

    # Verify cost calculations
    assert results["repair_cost"] == pytest.approx(155)
    assert results["overtime_cost"] == pytest.approx(0)
    assert results["deferral_cost"] == pytest.approx(0)
    assert results["cash_expenses"] == pytest.approx(155)

    assert results["calculated_objective"] == pytest.approx(155)
    assert results["objective_difference"] == pytest.approx(0)

    # Verify assignments
    assert set(results["assignments"]) == {
        ("J1", "B"),
        ("J2", "A"),
        ("J3", "B"),
    }

    assert results["completed_jobs"] == 3
    assert results["deferred_count"] == 0
    assert results["assigned_hours"] == {"A": 3, "B": 3}


def test_solution_cost_components():
    """Verify repair, overtime, and deferral costs separately."""

    # Parameters
    inputs = ModelInputs(
        hours={"J1": 5, "J2": 2},
        quotes={
            ("J1", "A"): 100,
            ("J2", "A"): 80,
        },
        regular_hours={"A": 4},
        max_overtime={"A": 2},
        overtime_surcharge={"A": 20},
        can_defer={"J1": False, "J2": True},
        deferral_penalty={"J1": 0, "J2": 30},
    )

    # Solve model
    results = solve_model(inputs)

    # Verify cost components
    assert results["status"] == "OPTIMAL"
    assert results["repair_cost"] == pytest.approx(100)
    assert results["overtime_cost"] == pytest.approx(20)
    assert results["deferral_cost"] == pytest.approx(30)
    assert results["cash_expenses"] == pytest.approx(120)
    assert results["objective"] == pytest.approx(150)
    assert results["objective_difference"] == pytest.approx(0)

    # Verify repair decisions
    assert results["assignments"] == [("J1", "A")]
    assert results["deferred_jobs"] == ["J2"]
    assert results["deferred_hours"] == pytest.approx(2)
    assert results["overtime_hours"] == {"A": 1}


def test_solution_without_feasible_assignment():
    """Verify that infeasible results do not contain solution values."""

    inputs = example_inputs()

    # Modify capacity
    inputs.regular_hours["A"] = 2

    # Solve model
    results = solve_model(inputs)

    # Verify infeasibility
    assert results["status"] == "INFEASIBLE"
    assert results["has_solution"] is False
    assert results["objective"] is None
    assert results["assignments"] == []
    assert results["deferred_jobs"] == []


def test_negative_repair_hours():
    """Reject negative repair durations."""

    inputs = example_inputs()
    inputs.hours["J1"] = -2

    with pytest.raises(ValueError, match="Invalid repair hours"):
        build_model(inputs)


def test_negative_contractor_capacity():
    """Reject negative contractor capacity."""

    inputs = example_inputs()
    inputs.regular_hours["A"] = -4

    with pytest.raises(ValueError, match="Invalid regular capacity"):
        build_model(inputs)


def test_negative_quote():
    """Reject negative repair costs."""

    inputs = example_inputs()
    inputs.quotes["J1", "A"] = -40

    with pytest.raises(ValueError, match="Invalid quote"):
        build_model(inputs)


def test_unknown_contractor():
    """Reject quotes for nonexistent contractors."""

    inputs = example_inputs()
    inputs.quotes["J1", "D"] = 50

    with pytest.raises(ValueError, match="unknown contractor"):
        build_model(inputs)


def test_missing_deferral_penalty():
    """Reject missing deferral penalty parameters."""

    inputs = example_inputs()
    del inputs.deferral_penalty["J1"]

    with pytest.raises(ValueError, match="Deferral penalties"):
        build_model(inputs)


def test_solver_information():
    """Verify solver settings and optimality information."""

    inputs = example_inputs()

    # Solve model
    results = solve_model(
        inputs,
        mip_gap=0.0001,
        seed=0,
        threads=1,
    )

    # Verify solver information
    solver = results["solver_information"]

    assert solver["mip_gap_tolerance"] == pytest.approx(0.0001)
    assert solver["seed"] == 0
    assert solver["threads"] == 1

    assert solver["objective_bound"] == pytest.approx(155)
    assert solver["optimality_gap"] == pytest.approx(0)

    assert solver["solution_count"] > 0
    assert solver["runtime_seconds"] >= 0


def test_infeasible_solver_information():
    """Verify solver information for an infeasible problem."""

    inputs = example_inputs()
    inputs.regular_hours["A"] = 2
    inputs.max_overtime["A"] = 0

    # Solve model
    results = solve_model(inputs)

    # Verify solver information
    solver = results["solver_information"]

    assert results["status"] == "INFEASIBLE"
    assert results["has_solution"] is False
    assert solver["solution_count"] == 0
    assert solver["optimality_gap"] is None
