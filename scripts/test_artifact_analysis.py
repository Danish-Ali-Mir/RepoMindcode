
from backend.services.artifact_service import (
    build_artifact_graph
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"


print("Testing RepoMindcode Artifact Analyzer")
print("=" * 60)

graph = build_artifact_graph(REPOSITORY)

producers = graph["producers"]
consumers = graph["consumers"]
edges = graph["edges"]


print("\nARTIFACT SUMMARY")
print("-" * 60)

print("Repository:", graph["repository"])
print("Artifacts produced:", len(producers))
print("Artifacts consumed:", len(consumers))
print("Artifact dependencies:", len(edges))


print("\nPRODUCERS")
print("-" * 60)

for item in producers:

    print(
        f'{item["file_path"]} '
        f'-- produces --> {item["artifact"]}'
    )


print("\nCONSUMERS")
print("-" * 60)

for item in consumers:

    print(
        f'{item["file_path"]} '
        f'-- consumes --> {item["artifact"]}'
    )


print("\nARTIFACT DEPENDENCIES")
print("-" * 60)

for edge in edges:

    print(
        f'{edge["producer"]} '
        f'-- produces --> {edge["artifact"]} '
        f'-- consumed by --> {edge["consumer"]}'
    )


print("\nArtifact analysis completed!")
