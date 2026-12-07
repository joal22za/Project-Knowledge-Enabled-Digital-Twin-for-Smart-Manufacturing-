from pathlib import Path
from simulator.simulator import ManufacturingSimulator
from student_code.src.digital_twin import DigitalTwin, EX
from rdflib import Literal, XSD

simulator = ManufacturingSimulator()

twin = DigitalTwin(
    Path("student_code/ontology/manufacturing.ttl")
)

# Assign the drilling operation to M1
result = simulator.apply_action({
    "type": "assign_job",
    "job": "JobA1",
    "machine": "M1"
})

assert result["accepted"]

# Complete drilling
for _ in range(2):
    simulator.step()

# Assign the assembly operation to M4
result = simulator.apply_action({
    "type": "assign_job",
    "job": "JobA1",
    "machine": "M4"
})

assert result["accepted"]

# Update before machine failure
snapshot = simulator.snapshot()
twin.update(snapshot, simulator.observations())

print("=== Before machine failure ===")
print("M4:", twin.graph.value(EX.M4, EX.hasState))
print("JobA1:", twin.graph.value(EX.JobA1, EX.hasJobState))

# Simulate a machine failure in the snapshot
snapshot["machines"]["M4"]["state"] = "Unavailable"
snapshot["jobs"]["JobA1"]["state"] = "Waiting"
snapshot["jobs"]["JobA1"]["assigned_machine"] = None

# Update after machine failure
twin.update(snapshot, [])

print("\n=== After machine failure ===")
print("M4:", twin.graph.value(EX.M4, EX.hasState))
print("JobA1:", twin.graph.value(EX.JobA1, EX.hasJobState))
print("Assigned machine:",
      twin.graph.value(EX.JobA1, EX.isAssignedTo))
print("Completed operation:",
      twin.graph.value(EX.JobA1, EX.completedOperation))
print("Next operation:",
      twin.graph.value(EX.JobA1, EX.nextOperation))

# Verify machine state
assert list(twin.graph.objects(EX.M4, EX.hasState)) == [
    Literal("Unavailable", datatype=XSD.string)
]

# Verify job state
assert list(twin.graph.objects(EX.JobA1, EX.hasJobState)) == [
    Literal("Waiting", datatype=XSD.string)
]

# Verify removal of assignments
assert not list(twin.graph.objects(EX.JobA1, EX.isAssignedTo))
assert not list(twin.graph.objects(EX.M4, EX.hasAssignedJob))

# Verify preservation of completed operations
assert (EX.JobA1, EX.completedOperation, EX.Drilling) in twin.graph

# Verify next operation
assert list(twin.graph.objects(EX.JobA1, EX.nextOperation)) == [
    EX.Assembly
]

print("\nAll machine failure tests passed!")