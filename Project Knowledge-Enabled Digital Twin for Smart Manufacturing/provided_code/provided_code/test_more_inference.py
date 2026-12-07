from rdflib import Graph, Namespace, RDF
from owlrl import DeductiveClosure, OWLRL_Semantics

g = Graph()
g.parse("student_code/ontology/manufacturing.ttl", format="turtle")

NS = Namespace("https://example.org/krr-manufacturing#")

# Create temporary product individuals
g.add((NS.TestProductA, RDF.type, NS.ProductA))
g.add((NS.TestProductB, RDF.type, NS.ProductB))
g.add((NS.TestProductC, RDF.type, NS.ProductC))

# Create a temporary production job
g.add((NS.TestJob, RDF.type, NS.ProductionJob))
g.add((NS.TestJob, NS.isAssignedTo, NS.M1))
g.add((NS.TestJob, NS.produces, NS.TestProductA))

# Run OWL reasoning
DeductiveClosure(OWLRL_Semantics).expand(g)

print("=== Inverse properties ===")
for machine, sensor in g.subject_objects(NS.monitoredBy):
    print(f"{machine.split('#')[-1]} monitoredBy {sensor.split('#')[-1]}")

print("\n=== Workstation inverse ===")
for machine, ws in g.subject_objects(NS.belongsToWorkstation):
    print(f"{machine.split('#')[-1]} belongsToWorkstation {ws.split('#')[-1]}")

print("\n=== Machine class membership ===")
for machine in [NS.M1, NS.M2, NS.M3, NS.M4, NS.M5, NS.M6]:
    if (machine, RDF.type, NS.Machine) in g:
        print(f"{machine.split('#')[-1]} is a Machine")

print("\n=== Product requirements ===")
for product in [NS.TestProductA, NS.TestProductB, NS.TestProductC]:
    for operation in g.objects(product, NS.requiresOperation):
        print(f"{product.split('#')[-1]} requires {operation.split('#')[-1]}")

print("\n=== Job assignment inverse ===")
for machine, job in g.subject_objects(NS.hasAssignedJob):
    print(f"{machine.split('#')[-1]} hasAssignedJob {job.split('#')[-1]}")

print("\n=== Product inverse ===")
for product, job in g.subject_objects(NS.producedBy):
    print(f"{product.split('#')[-1]} producedBy {job.split('#')[-1]}")