from pathlib import Path
from simulator.simulator import ManufacturingSimulator
from student_code.src.digital_twin import DigitalTwin
import clingo

simulator = ManufacturingSimulator()

twin = DigitalTwin(
    Path("student_code/ontology/manufacturing.ttl")
)

twin.update(
    simulator.snapshot(),
    simulator.observations()
)

# Export ASP facts from Task 5
facts = twin.to_asp()

# Initialize Clingo and find all answer sets
control = clingo.Control(["0"])

# Load facts and decision rules
control.add("base", [], facts)
control.load("student_code/asp/decision.lp")

control.ground([("base", [])])

# Display all valid assignments
with control.solve(yield_=True) as handle:
    for model in handle:
        assignments = [
            str(symbol)
            for symbol in model.symbols(shown=True)
            if symbol.name == "assign"
        ]

        print("Assignment:", assignments)