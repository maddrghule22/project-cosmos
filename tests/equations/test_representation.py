from cosmos.equations.representation import EquationRepresentation
from cosmos.validation.ode_validation import validate_ode_representation


def test_algebraic_and_ode_representation():
    alg = EquationRepresentation(
        equation_id="COSMOS-A02-001",
        expression="2*x**2 + 3*x + 1",
        variables=["x"],
        constants={"c2": 2.0, "c1": 3.0, "c0": 1.0},
        operators=["Add", "Mul", "Pow"],
        equation_type="algebraic",
    )
    assert alg.equation_type == "algebraic"

    ode = EquationRepresentation(
        equation_id="COSMOS-O03-001",
        expression="d2x/dt2 = -w**2*x",
        equation_type="ode",
        state_variables=["x"],
        independent_variable="t",
        derivative_order=2,
        parameters={"w": 2.0},
    )
    res = validate_ode_representation(ode, constraints={"w": "positive"})
    assert res["valid_ode_metadata"] is True
    assert res["physical_constraints"][0]["status"] == "passed"
