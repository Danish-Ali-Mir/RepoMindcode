
import ast
import os

from backend.services.vector_store import get_repository_chunks


def get_string_constants(node):
    """Extract string values from an AST expression."""

    return [
        child.value
        for child in ast.walk(node)
        if isinstance(child, ast.Constant)
        and isinstance(child.value, str)
    ]


def extract_artifact_operations(code):

    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []

    operations = []
    path_variables = {}

    # First, identify variables containing artifact paths
    for node in ast.walk(tree):

        if isinstance(node, ast.Assign):

            for target in node.targets:

                if isinstance(target, ast.Name):

                    values = get_string_constants(node.value)

                    if values:
                        path_variables[target.id] = values[0]

        elif isinstance(node, ast.AnnAssign):

            if isinstance(node.target, ast.Name) and node.value:

                values = get_string_constants(node.value)

                if values:
                    path_variables[node.target.id] = values[0]

    # Then identify artifact save/load operations
    for node in ast.walk(tree):

        if not isinstance(node, ast.Call):
            continue

        function = node.func

        # Detect joblib.dump() and joblib.load()
        if not (
            isinstance(function, ast.Attribute)
            and isinstance(function.value, ast.Name)
            and function.value.id == "joblib"
        ):
            continue

        function_name = function.attr

        if function_name == "dump":

            operation = "produce"

            # joblib.dump(model, filename)
            argument_index = 1

        elif function_name == "load":

            operation = "consume"

            # joblib.load(filename)
            argument_index = 0

        else:
            continue

        # Get the artifact path argument
        if len(node.args) > argument_index:

            argument = node.args[argument_index]

        else:

            argument = None

            for keyword in node.keywords:

                if keyword.arg in ("filename", "file"):
                    argument = keyword.value
                    break

        if argument is None:
            continue

        artifact_path = None

        # Direct string path
        if isinstance(argument, ast.Constant):

            if isinstance(argument.value, str):
                artifact_path = argument.value

        # Variable path, such as MODEL_PATH
        elif isinstance(argument, ast.Name):

            artifact_path = path_variables.get(
                argument.id
            )

        # Expression containing a string path
        else:

            values = get_string_constants(argument)

            if values:
                artifact_path = values[0]

        if artifact_path:

            operations.append({
                "operation": operation,
                "function": function_name,
                "artifact": artifact_path
            })

    return operations


def build_artifact_graph(repository):

    print("Building artifact dependency graph...")

    chunks = get_repository_chunks(repository)

    producers = []
    consumers = []

    seen_operations = set()

    for chunk in chunks:

        metadata = chunk["metadata"]

        file_path = metadata.get(
            "file_path",
            "unknown"
        )

        symbol = metadata.get(
            "name",
            "unknown"
        )

        operations = extract_artifact_operations(
            chunk["content"]
        )

        for operation in operations:

            artifact_info = {
                "file_path": file_path,
                "symbol": symbol,
                "artifact": operation["artifact"],
                "function": operation["function"]
            }

            operation_key = (
                operation["operation"],
                file_path,
                operation["artifact"]
            )

            if operation_key in seen_operations:
                continue

            seen_operations.add(operation_key)

            if operation["operation"] == "produce":
                producers.append(artifact_info)

            else:
                consumers.append(artifact_info)

    # Match producers and consumers by artifact filename
    edges = []

    for producer in producers:

        for consumer in consumers:

            producer_name = os.path.basename(
                producer["artifact"]
            )

            consumer_name = os.path.basename(
                consumer["artifact"]
            )

            if producer_name == consumer_name:

                edges.append({
                    "producer": producer["file_path"],
                    "consumer": consumer["file_path"],
                    "artifact": producer_name
                })

    return {
        "repository": repository,
        "producers": producers,
        "consumers": consumers,
        "edges": edges
    }
