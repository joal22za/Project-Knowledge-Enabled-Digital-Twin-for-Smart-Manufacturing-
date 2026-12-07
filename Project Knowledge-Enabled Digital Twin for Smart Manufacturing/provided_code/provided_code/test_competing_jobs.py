from pathlib import Path
from simulator.simulator import ManufacturingSimulator
from student_code.src.digital_twin import DigitalTwin
import clingo

simulator = ManufacturingSimulator.from_file(
    Path("simulator/scenarios/normal_flow.json")
)

twin = DigitalTwin(
    Path("student_code/ontology/manufacturing.ttl")
)

twin.update(
    simulator.snapshot(),
    simulator.observations()
)

facts = twin.to_asp()

control = clingo.Control(["0"])

control.add("base", [], facts)
control.load("student_code/asp/decision.lp")
control.ground([("base", [])])

model_count = 0

with control.solve(yield_=True) as handle:
    for model in handle:

        model_count += 1

        assignments = [
            symbol
            for symbol in model.symbols(shown=True)
            if symbol.name == "assign"
        ]

        jobs = [
            str(symbol.arguments[0])
            for symbol in assignments
        ]

        machines = [
            str(symbol.arguments[1])
            for symbol in assignments
        ]

        # Verify one machine per job
        assert len(jobs) == len(set(jobs))

        # Verify one job per machine
        assert len(machines) == len(set(machines))

        # Verify that assignments are generated
        assert assignments

        print(f"\nAnswer Set {model_count}")

        for assignment in assignments:
            print(assignment)

assert model_count > 0

print(f"\nTotal answer sets: {model_count}")
print("All competing job tests passed!")