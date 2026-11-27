
def create_chunks(parsed_items, repository=None, max_chunk_size=1500, overlap=2):

    chunks = []

    for item in parsed_items:

        code = item.get("code")

        if not code:
            continue

        lines = code.splitlines()

        metadata = {
            "repository": repository or "unknown",
            "type": item["type"],
            "name": item["name"],
            "file_path": item["file_path"],
            "language": "python",
            "start_line": item.get("start_line", 0),
            "end_line": item.get("end_line", 0),
            "docstring": item.get("docstring") or ""
        }

        current_chunk = []
        chunk_number = 1

        for line in lines:

            current_chunk.append(line)

            current_text = "\n".join(current_chunk)

            if len(current_text) >= max_chunk_size:

                chunks.append({
                    "content": current_text,
                    "metadata": {
                        **metadata,
                        "chunk_number": chunk_number
                    }
                })

                current_chunk = current_chunk[-overlap:] if overlap > 0 else []
                chunk_number += 1

        if current_chunk and (chunk_number == 1 or len(current_chunk) > overlap):

            chunks.append({
                "content": "\n".join(current_chunk),
                "metadata": {
                    **metadata,
                    "chunk_number": chunk_number
                }
            })

    return chunks
