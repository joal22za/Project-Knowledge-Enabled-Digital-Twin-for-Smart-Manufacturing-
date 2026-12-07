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

# Assign JobA1 to M1
result = simulator.apply_action({
    "type": "assign_job",
    "job": "JobA1",
    "machine": "M1"
})

assert result["accepted"]

# Update after assignment
twin.update(
    simulator.snapshot(),
    simulator.observations()
)

# Advance the simulator by two ticks
for _ in range(2):
    observations = simulator.step()
    twin.update(simulator.snapshot(), observations)

print("=== After completed drilling ===")

print("M1:", twin.graph.value(EX.M1, EX.hasState))
print("JobA1:", twin.graph.value(EX.JobA1, EX.hasJobState))

print("Completed operation:",
      twin.graph.value(EX.JobA1, EX.completedOperation))

print("Next operation:",
      twin.graph.value(EX.JobA1, EX.nextOperation))

print("Assigned machine:",
      twin.graph.value(EX.JobA1, EX.isAssignedTo))

# Verify machine and job states
assert list(twin.graph.objects(EX.M1, EX.hasState)) == [
    Literal("Idle", datatype=XSD.string)
]

assert list(twin.graph.objects(EX.JobA1, EX.hasJobState)) == [
    Literal("Waiting", datatype=XSD.string)
]

# Verify completed operation
assert (EX.JobA1, EX.completedOperation, EX.Drilling) in twin.graph

# Verify next operation
assert list(twin.graph.objects(EX.JobA1, EX.nextOperation)) == [
    EX.Assembly
]

# Verify removal of previous assignments
assert not list(twin.graph.objects(EX.JobA1, EX.isAssignedTo))

assert not list(twin.graph.objects(EX.M1, EX.hasAssignedJob))

print("\nAll completed operation tests passed!")