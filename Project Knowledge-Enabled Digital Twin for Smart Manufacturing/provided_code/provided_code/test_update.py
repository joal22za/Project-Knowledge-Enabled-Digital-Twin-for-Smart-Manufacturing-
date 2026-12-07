from pathlib import Path
from simulator.simulator import ManufacturingSimulator
from student_code.src.digital_twin import DigitalTwin, EX

simulator = ManufacturingSimulator()

twin = DigitalTwin(
    Path("student_code/ontology/manufacturing.ttl")
)

twin.update(
    simulator.snapshot(),
    simulator.observations()
)

print("=== Machine states ===")
for machine, state in twin.graph.subject_objects(EX.hasState):
    print(machine.split("#")[-1], state)

print("\n=== Job states ===")
for job, state in twin.graph.subject_objects(EX.hasJobState):
    print(job.split("#")[-1], state)

print("\n=== Next operations ===")
for job, operation in twin.graph.subject_objects(EX.nextOperation):
    print(job.split("#")[-1], operation.split("#")[-1])

print("\n=== Machine capabilities ===")
for machine, operation in twin.graph.subject_objects(EX.canPerformOperation):
    print(machine.split("#")[-1], operation.split("#")[-1])

print("\n=== Observations ===")
for observation, value in twin.graph.subject_objects(EX.hasValue):
    print(observation.split("#")[-1], value)