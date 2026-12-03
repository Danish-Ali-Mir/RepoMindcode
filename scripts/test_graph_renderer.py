
import os
import webbrowser

from backend.services.graph_renderer import (
    render_codebase_graph
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"


print("Testing RepoMindcode Interactive Graph")
print("=" * 60)

output_path = render_codebase_graph(
    REPOSITORY
)


print("\nGRAPH GENERATION SUMMARY")
print("-" * 60)

if os.path.exists(output_path):

    print("Status: Successful")
    print("File:", output_path)
    print("File size:", os.path.getsize(output_path), "bytes")

    # Open graph in the default browser
    webbrowser.open(
        os.path.abspath(output_path)
    )

else:

    print("Graph generation failed!")


print("\nInteractive graph test completed!")
