"""Implement your RDF digital twin here."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

from rdflib import Graph, Namespace, Literal, RDF, XSD

from student_code.provided.kg_to_asp import asp_name, graph_to_asp
from student_code.provided.owl_reasoner import run_owl_reasoner

EX = Namespace("https://example.org/krr-manufacturing#")


class DigitalTwin:
    def __init__(self, ontology_path: Path) -> None:
        self.ontology_path = ontology_path
        # This graph is the semantic view used by queries and ASP export.
        self.graph = Graph()
        self.observation_counter = 0
        # Map normalized ASP names back to exact simulator IDs (e.g. joba1 -> JobA1).
        self.entity_names: dict[str, str] = {}

    def update(self, snapshot: dict[str, Any], observations: Iterable[dict[str, Any]]) -> None:
        """Update the RDF graph from the latest simulator state."""
        # Task 3
        # Rebuild the graph from the ontology and current asserted facts
        self.graph = Graph()
        self.graph.parse(self.ontology_path, format="turtle")
        self.entity_names.clear()
        # Preserve observation history if desired
        # Observation history is not preserved in this implementation.
        # Represent current machine states without retaining stale states
        for machine_id, machine in snapshot["machines"].items():
            machine_uri = EX[machine_id]
            self.graph.add((
                machine_uri,
                EX.hasState,
                Literal(machine["state"], datatype=XSD.string)
            ))
            self.remember(machine_id)
        # Represent products and production jobs
        # Products
        for product_id, product in snapshot["products"].items():
            product_uri = EX[product_id]
            self.graph.add((
                product_uri,
                RDF.type,
                EX[product["product_type"]]
            ))
            self.remember(product_id)
        # Production jobs
        for job_id, job in snapshot["jobs"].items():
            job_uri = EX[job_id]
            self.graph.add((
                job_uri,
                RDF.type,
                EX.ProductionJob
            ))
            self.graph.add((
                job_uri,
                EX.hasJobState,
                Literal(job["state"], datatype=XSD.string)
            ))
            self.graph.add((
                job_uri,
                EX.produces,
                EX[job["product"]]
            ))
            self.remember(job_id)
            # Represent next and completed operations
            # and current assignments
            # Next operation
            if job["next_operation"] is not None:
                self.graph.add((
                    job_uri,
                    EX.nextOperation,
                    EX[job["next_operation"]]
                ))
            # Completed operations
            for operation in job["completed_operations"]:
                self.graph.add((
                    job_uri,
                    EX.completedOperation,
                    EX[operation]
                ))
            # Current machine assignment
            if job["assigned_machine"] is not None:
                self.graph.add((
                    job_uri,
                    EX.isAssignedTo,
                    EX[job["assigned_machine"]]
                ))
        # Translate sensor observations into RDF individuals
        for observation in observations:
            if observation["type"] != "SensorObservation":
                continue
            self.observation_counter += 1
            observation_uri = EX[
                f"Observation{self.observation_counter}"
            ]
            self.graph.add((
                observation_uri,
                RDF.type,
                EX.Observation
            ))
            self.graph.add((
                observation_uri,
                EX.observesMachine,
                EX[observation["observes"]]
            ))
            self.graph.add((
                observation_uri,
                EX.hasTick,
                Literal(observation["tick"], datatype=XSD.integer)
            ))
            self.graph.add((
                observation_uri,
                EX.hasValue,
                Literal(observation["value"], datatype=XSD.string)
            ))
        # Invoke self.reason() after the explicit graph is complete
        self.reason()
        
    def reason(self) -> None:
        """Materialize OWL 2 RL over the current asserted graph."""
        self.graph = run_owl_reasoner(self.graph)

    def query_file(self, path: Path) -> list[dict[str, str]]:
        """Provided SPARQL execution helper."""
        # SELECT bindings become dictionaries keyed by SPARQL variable name.
        # Values are strings for display; datatype information is not retained here.
        rows = self.graph.query(path.read_text(encoding="utf-8"))
        return [{str(key): str(value) for key, value in row.asdict().items()} for row in rows]

    def to_asp(self) -> str:
        """Use the KG-to-ASP adapter you complete."""
        return graph_to_asp(self.graph)

    def remember(self, identifier: str) -> None:
        """Register simulator IDs while you represent their entities in RDF."""
        self.entity_names[asp_name(identifier)] = identifier

    def simulator_name(self, identifier: str) -> str:
        """Resolve an ASP name for an action; register job IDs with remember()."""
        return self.entity_names.get(identifier, identifier.upper() if identifier.startswith("m") else identifier)
