import json
from pathlib import Path
from simulator.simulator import ManufacturingSimulator
from student_code.src.digital_twin import DigitalTwin
from student_code.src.asp_reasoner import AspReasoner

scenario = json.loads(
    Path("simulator/scenarios/machine_unavailable.json").read_text()
)

scenario["initial_jobs"] = [scenario["initial_jobs"][0]]
scenario["scheduled_events"] = [
    {"tick": 1, "event": "machine_state", "machine": "M5", "state": "Unavailable"},
    {"tick": 4, "event": "machine_state", "machine": "M4", "state": "Unavailable"},
    {"tick": 4, "event": "machine_state", "machine": "M5", "state": "Idle"}
]

simulator = ManufacturingSimulator(scenario)
twin = DigitalTwin(Path("student_code/ontology/manufacturing.ttl"))
reasoner = AspReasoner(Path("student_code/asp/decision.lp"))
observations = simulator.observations()
reassignment_verified = False

for _ in range(60):
    if simulator.is_complete():
        break
    snapshot = simulator.snapshot()
    tick = snapshot["tick"]
    job = snapshot["jobs"]["JobA1"]
    twin.update(snapshot, observations)
    facts = twin.to_asp()
    result = reasoner.decide(facts, twin)

    if tick == 3:
        assert job["assigned_machine"] == "M4"
        assert job["state"] == "Processing"
        print("JobA1 is processing on M4.")

    if tick == 4:
        assert snapshot["machines"]["M4"]["state"] == "Unavailable"
        assert job["state"] == "Waiting"
        assert job["assigned_machine"] is None
        assert job["completed_operations"] == ["Drilling"]
        assert job["next_operation"] == "Assembly"
        print("Machine failure detected.")
        print("Completed operations preserved.")
        assert {
            "type": "assign_job",
            "job": "JobA1",
            "machine": "M5"
        } in result.actions
        print("ASP selected M5 for reassignment.")

    if tick == 5:
        assert job["assigned_machine"] == "M5"
        assert job["state"] == "Processing"
        reassignment_verified = True
        print("JobA1 successfully reassigned to M5.")

    observations = simulator.step(result.actions)

assert reassignment_verified
assert simulator.is_complete()
assert simulator.snapshot()["jobs"]["JobA1"]["state"] == "Completed"

print("JobA1 completed all required operations.")
print("All reassignment tests passed!")