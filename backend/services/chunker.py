
def create_chunks(
    parsed_items,
    repository=None,
    max_chunk_size=1500,
    overlap=2
):

    chunks = []

    for item in parsed_items:

        code = item.get("code")

        if not code:
            continue

        lines = code.splitlines()

        file_path = item.get("file_path", "unknown")
        item_type = item.get("type", "unknown")
        item_name = item.get("name", "unknown")

        # Identify the source file
        file_name = file_path.replace("\\", "/").split("/")[-1]

        # Identify the module containing this code
        module_name = file_name.rsplit(".", 1)[0]

        # Build structural metadata
        metadata = {
            "repository": repository or "unknown",
            "type": item_type,
            "name": item_name,
            "file_path": file_path,
            "file_name": file_name,
            "module_name": module_name,
            "language": "python",
            "docstring": item.get("docstring") or "",
            "parent_module": module_name,
            "relationship_group": f"{repository or 'unknown'}:{file_path}"
        }

        original_start_line = item.get("start_line", 0)

        current_chunk = []
        chunk_number = 1
        chunk_start_index = 0

        for line_index, line in enumerate(lines):

            current_chunk.append(line)

            current_text = "\n".join(current_chunk)

            if len(current_text) >= max_chunk_size:

                chunks.append({
                    "content": current_text,
                    "metadata": {
                        **metadata,
                        "start_line": original_start_line + chunk_start_index,
                        "end_line": original_start_line + line_index,
                        "chunk_number": chunk_number
                    }
                })

                overlap_count = min(overlap, len(current_chunk))

                current_chunk = (
                    current_chunk[-overlap_count:]
                    if overlap_count > 0
                    else []
                )

                chunk_start_index = (
                    line_index - len(current_chunk) + 1
                )

                chunk_number += 1

        if current_chunk and (
            chunk_number == 1 or len(current_chunk) > overlap
        ):

            chunks.append({
                "content": "\n".join(current_chunk),
                "metadata": {
                    **metadata,
                    "start_line": original_start_line + chunk_start_index,
                    "end_line": original_start_line + len(lines) - 1,
                    "chunk_number": chunk_number
                }
            })

    return chunks
