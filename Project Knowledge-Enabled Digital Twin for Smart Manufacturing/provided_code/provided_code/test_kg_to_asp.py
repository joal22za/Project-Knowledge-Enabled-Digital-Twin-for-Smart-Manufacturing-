from pathlib import Path
from simulator.simulator import ManufacturingSimulator
from student_code.src.digital_twin import DigitalTwin

simulator = ManufacturingSimulator()

twin = DigitalTwin(
    Path("student_code/ontology/manufacturing.ttl")
)

twin.update(
    simulator.snapshot(),
    simulator.observations()
)

print("=== Exported ASP facts ===")
print(twin.to_asp())