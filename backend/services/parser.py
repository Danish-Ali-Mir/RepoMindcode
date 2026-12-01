
import ast


def parse_python_file(file_path, source_code):
    try:
        tree = ast.parse(source_code)
    except SyntaxError:
        return []

    parsed_items = []
    module_statements = []

    for node in tree.body:

        # Extract imports
        if isinstance(node, ast.Import):
            for alias in node.names:
                parsed_items.append({
                    "type": "import",
                    "name": alias.name,
                    "file_path": file_path,
                    "code": ast.get_source_segment(source_code, node)
                })

        elif isinstance(node, ast.ImportFrom):
            parsed_items.append({
                "type": "import",
                "name": node.module or "",
                "file_path": file_path,
                "code": ast.get_source_segment(source_code, node)
            })

        # Extract functions
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            parsed_items.append({
                "type": "function",
                "name": node.name,
                "start_line": node.lineno,
                "end_line": node.end_lineno,
                "docstring": ast.get_docstring(node),
                "code": ast.get_source_segment(source_code, node),
                "file_path": file_path
            })

        # Extract classes
        elif isinstance(node, ast.ClassDef):
            parsed_items.append({
                "type": "class",
                "name": node.name,
                "start_line": node.lineno,
                "end_line": node.end_lineno,
                "docstring": ast.get_docstring(node),
                "code": ast.get_source_segment(source_code, node),
                "file_path": file_path
            })

        # Collect standalone module-level statements
        else:
            module_statements.append(node)

    # Extract module-level executable code
    if module_statements:

        code_segments = [
            ast.get_source_segment(source_code, node)
            for node in module_statements
        ]

        code_segments = [
            segment for segment in code_segments if segment
        ]

        if code_segments:
            parsed_items.append({
                "type": "module",
                "name": "module-level pipeline",
                "start_line": module_statements[0].lineno,
                "end_line": module_statements[-1].end_lineno,
                "docstring": "",
                "code": "\n\n".join(code_segments),
                "file_path": file_path
            })

    return parsed_items
