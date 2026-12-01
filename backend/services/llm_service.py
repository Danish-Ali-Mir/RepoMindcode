
import requests

from backend.services.retrieval_service import retrieve_relevant_code


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:3b"


def answer_question(query, repository=None, n_results=5):

    print("Retrieving relevant code...")

    retrieved_items = retrieve_relevant_code(
        query,
        n_results=n_results,
        repository=repository
    )

    if not retrieved_items:
        return "I couldn't find sufficiently relevant code in the selected repository."

    # Build context from retrieved code
    context_parts = []

    for index, item in enumerate(retrieved_items, start=1):

        metadata = item["metadata"]

        source = f"""
Source [{index}]
Repository: {metadata.get('repository')}
File: {metadata.get('file_path')}
Name: {metadata.get('name')}
Type: {metadata.get('type')}

Code:
{item['content'][:2500]}
"""

        context_parts.append(source)

    context = "\n".join(context_parts)

    # Build prompt
    prompt = f"""
You are RepoMindcode, an AI assistant that explains GitHub repositories.

Selected repository: {repository or "All indexed repositories"}

Answer the user's question using only the retrieved source code.

Rules:
1. Explain the code clearly and step by step.
2. Connect related code across different files.
3. Answer every part of the user's question.
4. Complete all requested sections before ending.
5. Use citations such as [1] and [2].
6. Never invent code, filenames, or functionality.
7. If information is missing, explicitly mention it.
8. Avoid unnecessary code blocks.
9. Keep the explanation organized and concise.

Retrieved Code:
{context}

User Question:
{query}

Answer:
"""

    print("Generating answer with Qwen...")

    try:

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.2,
                    "num_predict": 1500
                }
            },
            timeout=600
        )

        response.raise_for_status()

        answer = response.json()["response"].strip()

    except requests.exceptions.Timeout:
        return (
            "Qwen took too long to generate an answer. "
            "Try reducing the number of retrieved chunks."
        )

    except requests.exceptions.ConnectionError:
        return (
            "Could not connect to Ollama. "
            "Make sure Ollama is running on your computer."
        )

    except requests.exceptions.RequestException as error:
        return f"Ollama request failed: {error}"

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
