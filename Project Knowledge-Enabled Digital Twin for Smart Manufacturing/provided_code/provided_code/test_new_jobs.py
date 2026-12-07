from pathlib import Path
from simulator.simulator import ManufacturingSimulator
from student_code.src.digital_twin import DigitalTwin, EX
from rdflib import RDF, Literal, XSD

simulator = ManufacturingSimulator.from_file(
    Path("simulator/scenarios/normal_flow.json")
)

twin = DigitalTwin(
    Path("student_code/ontology/manufacturing.ttl")
)

# Initial factory state
snapshot = simulator.snapshot()
twin.update(snapshot, simulator.observations())

initial_jobs = set(snapshot["jobs"])

print("=== Initial jobs ===")
print(initial_jobs)

# Advance until a new job arrives
for _ in range(100):
    observations = simulator.step()
    snapshot = simulator.snapshot()

    twin.update(snapshot, observations)

    new_jobs = set(snapshot["jobs"]) - initial_jobs

    if new_jobs:
        break

assert new_jobs, "No new jobs arrived within 100 ticks"

# Verify newly arrived jobs
print("\n=== New jobs ===")

for job_id in sorted(new_jobs):

    job_uri = EX[job_id]
    job = snapshot["jobs"][job_id]
    product_id = job["product"]
    product_uri = EX[product_id]

    print("Job:", job_id)
    print("State:", twin.graph.value(job_uri, EX.hasJobState))
    print("Product:", product_id)
    print("Next operation:",
          twin.graph.value(job_uri, EX.nextOperation))

    # Verify production job
    assert (job_uri, RDF.type, EX.ProductionJob) in twin.graph

    # Verify job state
    assert (job_uri, EX.hasJobState,
            Literal(job["state"], datatype=XSD.string)) in twin.graph

    # Verify product relationship
    assert (job_uri, EX.produces, product_uri) in twin.graph

    # Verify inferred product class
    assert (product_uri, RDF.type, EX.Product) in twin.graph

    # Verify next operation
    assert (job_uri, EX.nextOperation,
            EX[job["next_operation"]]) in twin.graph

    # Verify inferred product requirements
    requirements = list(
        twin.graph.objects(product_uri, EX.requiresOperation)
    )

    assert requirements

    print("Required operations:", [
        operation.split("#")[-1]
        for operation in requirements
    ])

print("\nAll new job tests passed!")