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

# Export RDF knowledge to ASP
facts = twin.to_asp()

# Initialize Clingo
control = clingo.Control()

# Load ASP facts
control.add("base", [], facts)

# Ground the ASP program
control.ground([("base", [])])

# Solve the ASP program
result = control.solve(
    on_model=lambda model: print(model)
)

assert result.satisfiable

print("\nClingo compatibility test passed!")