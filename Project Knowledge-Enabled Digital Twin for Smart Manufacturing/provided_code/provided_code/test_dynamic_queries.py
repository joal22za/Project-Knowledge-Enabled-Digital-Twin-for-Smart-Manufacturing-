from pathlib import Path
from simulator.simulator import ManufacturingSimulator
from student_code.src.digital_twin import DigitalTwin, EX

simulator = ManufacturingSimulator()

twin = DigitalTwin(
    Path("student_code/ontology/manufacturing.ttl")
)

query_folder = Path("student_code/queries")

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

# Update the knowledge graph
twin.update(
    simulator.snapshot(),
    simulator.observations()
)

# Expected number of results after assignment
expected = {
    "available_machines.rq": 5,
    "machine_capabilities.rq": 7,
    "machine_sensors.rq": 6,
    "next_operation.rq": 1,
    "processing_machines.rq": 1,
    "suitable_machines.rq": 0
}

# Execute and verify all queries
for filename, expected_count in expected.items():

    results = twin.query_file(query_folder / filename)

    print(f"\n=== {filename} ===")

    for result in results:
        print(result)

    print(f"Expected: {expected_count}")
    print(f"Actual: {len(results)}")

    assert len(results) == expected_count

# Verify the processing machine and job
processing = twin.query_file(
    query_folder / "processing_machines.rq"
)

assert processing == [{
    "machine": str(EX.M1),
    "job": str(EX.JobA1)
}]

# Verify that M1 is no longer available
available = twin.query_file(
    query_folder / "available_machines.rq"
)

assert str(EX.M1) not in [
    row["machine"] for row in available
]

print("\nAll dynamic SPARQL query tests passed!")