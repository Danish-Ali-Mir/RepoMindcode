
import requests

from backend.services.retrieval_service import retrieve_relevant_code


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:3b"


def answer_question(query, n_results=3):

    print("Retrieving relevant code...")

    retrieved_items = retrieve_relevant_code(
        query,
        n_results=n_results
    )

    if not retrieved_items:
        return "I couldn't find relevant code in the repository."

    # Prepare code context
    context = ""

    for index, item in enumerate(retrieved_items, start=1):

        metadata = item["metadata"]

        context += f"""
Source {index}
File: {metadata.get('file_path')}
Name: {metadata.get('name')}
Type: {metadata.get('type')}

Code:
{item['content']}

-------------------------
"""

    # Build the LLM prompt
    prompt = f"""
You are RepoMindcode, an AI assistant that explains GitHub repositories.

Answer the user's question using the retrieved source code below.

Rules:
1. Explain the code clearly and accurately.
2. Use the provided code as your primary evidence.
3. Mention relevant filenames and function or class names.
4. Do not invent code or functionality.
5. If the context is insufficient, clearly say so.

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

    result = response.json()

    return result["response"].strip()
