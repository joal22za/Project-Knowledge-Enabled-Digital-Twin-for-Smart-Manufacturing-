from rdflib import Graph, Namespace
from owlrl import DeductiveClosure, OWLRL_Semantics

g = Graph()
g.parse("student_code/ontology/manufacturing.ttl", format="turtle")

NS = Namespace("https://example.org/krr-manufacturing#")

print("Before inference:")

for machine, operation in g.subject_objects(NS.canPerformOperation):
    print(machine, operation)

DeductiveClosure(OWLRL_Semantics).expand(g)

print("\nAfter inference:")

for machine, operation in g.subject_objects(NS.canPerformOperation):
    print(machine.split("#")[-1], operation.split("#")[-1])