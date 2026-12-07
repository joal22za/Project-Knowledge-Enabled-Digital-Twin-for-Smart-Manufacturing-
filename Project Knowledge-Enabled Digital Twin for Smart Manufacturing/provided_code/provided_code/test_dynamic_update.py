from pathlib import Path
from simulator.simulator import ManufacturingSimulator
from student_code.src.digital_twin import DigitalTwin, EX
from rdflib import Literal, XSD

simulator = ManufacturingSimulator()

twin = DigitalTwin(
    Path("student_code/ontology/manufacturing.ttl")
)

# Initial factory state
twin.update(
    simulator.snapshot(),
    simulator.observations()
)

print("=== Before assignment ===")
print("M1:", twin.graph.value(EX.M1, EX.hasState))
print("JobA1:", twin.graph.value(EX.JobA1, EX.hasJobState))

# Assign JobA1 to M1
result = simulator.apply_action({
    "type": "assign_job",
    "job": "JobA1",
    "machine": "M1"
})

assert result["accepted"]

# Update the digital twin
twin.update(
    simulator.snapshot(),
    simulator.observations()
)

print("\n=== After assignment ===")
print("M1:", twin.graph.value(EX.M1, EX.hasState))
print("JobA1:", twin.graph.value(EX.JobA1, EX.hasJobState))
print("Assigned machine:", twin.graph.value(EX.JobA1, EX.isAssignedTo))

# Verify that outdated states are removed
assert list(twin.graph.objects(EX.M1, EX.hasState)) == [
    Literal("Processing", datatype=XSD.string)
]

assert list(twin.graph.objects(EX.JobA1, EX.hasJobState)) == [
    Literal("Processing", datatype=XSD.string)
]

# Verify the current assignment
assert (EX.JobA1, EX.isAssignedTo, EX.M1) in twin.graph

# Verify inferred inverse assignment
assert (EX.M1, EX.hasAssignedJob, EX.JobA1) in twin.graph

print("\nAll dynamic state tests passed!")