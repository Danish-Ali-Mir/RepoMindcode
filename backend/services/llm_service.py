
import requests

from backend.services.retrieval_service import retrieve_relevant_code


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:3b"


def answer_question(
    query,
    repository=None,
    n_results=5
):

    print("Retrieving relevant code...")

    retrieved_items = retrieve_relevant_code(
        query,
        n_results=n_results,
        repository=repository
    )

    if not retrieved_items:
        return "I couldn't find sufficiently relevant code in the selected repository."

    # Prepare context
    context = ""

    for index, item in enumerate(retrieved_items, start=1):

        metadata = item["metadata"]

        context += f"""
Source [{index}]
Repository: {metadata.get('repository')}
File: {metadata.get('file_path')}
Name: {metadata.get('name')}
Type: {metadata.get('type')}
Start line: {metadata.get('start_line', 'Unknown')}
End line: {metadata.get('end_line', 'Unknown')}

Code:
{item['content']}

-------------------------
"""

    prompt = f"""
You are RepoMindcode, an AI assistant that explains GitHub repositories.

Selected repository: {repository or "All indexed repositories"}

Answer the user's question using the retrieved source code.

Instructions:
1. Explain the code clearly.
2. Use retrieved code as your primary evidence.
3. Refer to sources using citations such as [1] or [2].
4. Do not invent functions, filenames, or line numbers.
5. If the context is insufficient, clearly say so.
6. Keep your answer focused.

Retrieved Code:
{context}

User Question:
{query}

Answer:
"""

    print("Generating answer with Qwen...")

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False
        },
        timeout=180
    )

    response.raise_for_status()

    answer = response.json()["response"].strip()

    # Generate source references
    sources = "\n\nSource References:\n"

    for index, item in enumerate(retrieved_items, start=1):

        metadata = item["metadata"]

        sources += (
            f"\n[{index}] "
            f"{metadata.get('repository', 'Unknown repository')} | "
            f"{metadata.get('file_path', 'Unknown file')} | "
            f"{metadata.get('name', 'Unknown name')}"
        )

        start_line = metadata.get("start_line")
        end_line = metadata.get("end_line")

        if start_line is not None and end_line is not None:
            sources += f" | Lines {start_line}-{end_line}"

        sources += "\n"

    return answer + sources
