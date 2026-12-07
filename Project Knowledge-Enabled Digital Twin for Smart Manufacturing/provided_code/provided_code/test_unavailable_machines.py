from pathlib import Path
from simulator.simulator import ManufacturingSimulator
from student_code.src.digital_twin import DigitalTwin
import clingo

simulator = ManufacturingSimulator()

twin = DigitalTwin(
    Path("student_code/ontology/manufacturing.ttl")
)


def test_assignment(m1_state, m2_state, expected):

    snapshot = simulator.snapshot()

    snapshot["machines"]["M1"]["state"] = m1_state
    snapshot["machines"]["M2"]["state"] = m2_state

    twin.update(snapshot, [])

    facts = twin.to_asp()

    control = clingo.Control(["0"])

    control.add("base", [], facts)
    control.load("student_code/asp/decision.lp")
    control.ground([("base", [])])

    model_count = 0

    with control.solve(yield_=True) as handle:
        for model in handle:

            model_count += 1

            assignments = {
                str(symbol)
                for symbol in model.symbols(shown=True)
                if symbol.name == "assign"
            }

            assert assignments == expected

    assert model_count > 0

    print(f"M1: {m1_state}, M2: {m2_state}")
    print(f"Expected assignments: {expected}")
    print("Test passed!\n")


# Test unavailable machine
test_assignment(
    "Unavailable",
    "Idle",
    {"assign(joba1,m2)"}
)

# Test processing machine
test_assignment(
    "Processing",
    "Idle",
    {"assign(joba1,m2)"}
)

# Test no suitable available machines
test_assignment(
    "Unavailable",
    "Unavailable",
    set()
)

print("All unavailable machine tests passed!")