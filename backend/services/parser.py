
import ast


def parse_python_file(file_path, source_code):
    try:
        tree = ast.parse(source_code)
    except SyntaxError:
        return []

    parsed_items = []

    for node in tree.body:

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

    return parsed_items
