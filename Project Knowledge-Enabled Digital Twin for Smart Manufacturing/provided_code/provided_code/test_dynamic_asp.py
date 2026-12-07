from pathlib import Path
from simulator.simulator import ManufacturingSimulator
from student_code.src.digital_twin import DigitalTwin

simulator = ManufacturingSimulator()

twin = DigitalTwin(
    Path("student_code/ontology/manufacturing.ttl")
)

# Initial factory state
twin.update(
    simulator.snapshot(),
    simulator.observations()
)

facts = set(twin.to_asp().splitlines())

assert "machine_state(m1,idle)." in facts
assert "job_state(joba1,waiting)." in facts
assert "next_operation(joba1,drilling)." in facts

print("Initial state test passed!")

# Assign JobA1 to M1
result = simulator.apply_action({
    "type": "assign_job",
    "job": "JobA1",
    "machine": "M1"
})

assert result["accepted"]

twin.update(
    simulator.snapshot(),
    simulator.observations()
)

facts = set(twin.to_asp().splitlines())

# Verify current states and assignment
assert "machine_state(m1,processing)." in facts
assert "job_state(joba1,processing)." in facts
assert "assigned_to(joba1,m1)." in facts

# Verify removal of outdated facts
assert "machine_state(m1,idle)." not in facts
assert "job_state(joba1,waiting)." not in facts

print("Assignment test passed!")

# Complete drilling
for _ in range(2):
    observations = simulator.step()
    twin.update(simulator.snapshot(), observations)

facts = set(twin.to_asp().splitlines())

# Verify completed operation
assert "completed_operation(joba1,drilling)." in facts
assert "next_operation(joba1,assembly)." in facts
assert "machine_state(m1,idle)." in facts
assert "job_state(joba1,waiting)." in facts

# Verify removal of outdated facts
assert "assigned_to(joba1,m1)." not in facts
assert "next_operation(joba1,drilling)." not in facts
assert "machine_state(m1,processing)." not in facts
assert "job_state(joba1,processing)." not in facts

print("Completed operation test passed!")

print("\nAll dynamic ASP export tests passed!")