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

query_folder = Path("student_code/queries")

for query_path in sorted(query_folder.glob("*.rq")):

    print(f"\n=== {query_path.name} ===")

    results = twin.query_file(query_path)

    for result in results:
        print(result)

    print(f"Number of results: {len(results)}")