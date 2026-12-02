
import re
import requests

from backend.services.retrieval_service import retrieve_relevant_code


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:3b"


def generate_with_ollama(prompt):

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_predict": 1800
            }
        },
        timeout=600
    )

    response.raise_for_status()

    return response.json()["response"].strip()


def answer_question(query, repository=None, n_results=5):

    print("Retrieving relevant code...")

    retrieved_items = retrieve_relevant_code(
        query,
        n_results=n_results,
        repository=repository
    )

    if not retrieved_items:
        return (
            "I couldn't find sufficiently relevant code "
            "in the selected repository."
        )

    # Build source context
    context_parts = []
    source_references = {}

    for index, item in enumerate(retrieved_items, start=1):

        metadata = item["metadata"]
        source_id = f"S{index}"

        source_references[source_id] = {
            "file": metadata.get("file_path", "Unknown"),
            "name": metadata.get("name", "Unknown"),
            "type": metadata.get("type", "Unknown"),
            "start_line": metadata.get("start_line", "Unknown"),
            "end_line": metadata.get("end_line", "Unknown")
        }

        source = f"""
SOURCE ID: [{source_id}]
Repository: {metadata.get('repository', 'Unknown')}
File: {metadata.get('file_path', 'Unknown')}
Name: {metadata.get('name', 'Unknown')}
Type: {metadata.get('type', 'Unknown')}
Lines: {metadata.get('start_line', 'Unknown')}-{metadata.get('end_line', 'Unknown')}

CODE:
{item['content'][:2500]}
"""

        context_parts.append(source)

    context = "\n".join(context_parts)

    # Build source map
    source_map = "\n".join(
        f"[{source_id}] = {reference['file']} | "
        f"{reference['name']} | {reference['type']}"
        for source_id, reference in source_references.items()
    )

    # First pass: Generate answer
    prompt = f"""
You are RepoMindcode, an AI assistant that explains
GitHub repositories.

Answer the user's question using ONLY the retrieved code.

AVAILABLE SOURCE MAP:
{source_map}

STRICT RULES:

1. Cite technical claims using [S1], [S2], etc.
2. Every citation must support the claim.
3. Use the source map to identify the correct file and symbol.
4. A function and a class are different sources.
5. Never attribute code to the wrong file.
6. Never invent API endpoints, functions, variables or behavior.
7. Do not assume that code exists just because it is common practice.
8. If information is unavailable, explicitly say so.
9. Avoid reproducing code snippets unless the exact code is present
   in the retrieved sources.

ANSWER REQUIREMENTS:

1. Answer every numbered part of the question.
2. Explain the workflow step by step.
3. Explain how the relevant files work together.
4. Use clear headings.
5. Add inline citations immediately after technical claims.

RETRIEVED CODE:

{context}

USER QUESTION:

{query}

Generate a complete, evidence-based answer.
"""

    print("Generating initial answer...")

    try:

        draft_answer = generate_with_ollama(prompt)

        # Second pass: Verify claims and citations
        verification_prompt = f"""
You are a strict code-evidence reviewer.

Your task is to verify and correct the draft answer below.

AVAILABLE SOURCE MAP:
{source_map}

ACTUAL RETRIEVED CODE:
{context}

DRAFT ANSWER:
{draft_answer}

ORIGINAL USER QUESTION:
{query}

VERIFICATION RULES:

1. Check every technical claim against the actual code.
2. Check whether every citation refers to the correct source.
3. Correct citations that point to the wrong file or symbol.
4. Remove claims that are not supported by the retrieved code.
5. If a requested detail cannot be verified, say:
   "This detail is not available in the retrieved code."
6. Never create new source IDs.
7. Do not invent missing implementation details.
8. Do not add new code examples.
9. Preserve useful explanations that are supported by the code.
10. Answer all requested sections as completely as the evidence allows.

Return only the corrected answer with inline citations.
Do not include a separate verification report.
"""

        print("Verifying answer and citations...")

        verified_answer = generate_with_ollama(
            verification_prompt
        )

    except requests.exceptions.Timeout:
        return (
            "Qwen took too long to respond. "
            "Try reducing the number of retrieved chunks."
        )

    except requests.exceptions.ConnectionError:
        return (
            "Could not connect to Ollama. "
            "Make sure Ollama is running."
        )

    except requests.exceptions.RequestException as error:
        return f"Ollama request failed: {error}"

    # Validate that cited IDs actually exist
    cited_ids = set(
        re.findall(r"\[(S\d+)\]", verified_answer)
    )

    valid_ids = set(source_references.keys())

    invalid_ids = cited_ids - valid_ids

    if invalid_ids:
        verified_answer += (
            "\n\nWARNING: Invalid citation IDs detected: "
            + ", ".join(sorted(invalid_ids))
        )

    if not cited_ids:
        verified_answer += (
            "\n\nWARNING: No valid inline citations were generated."
        )

    # Build source references
    sources = "\n\nSOURCE REFERENCES\n"

    for source_id, reference in source_references.items():

        sources += (
            f"\n[{source_id}] "
            f"{reference['file']} | "
            f"{reference['name']} | "
            f"{reference['type']}"
        )

        if (
            reference["start_line"] != "Unknown"
            and reference["end_line"] != "Unknown"
        ):
            sources += (
                f" | Lines "
                f"{reference['start_line']}-"
                f"{reference['end_line']}"
            )

        sources += "\n"

    return verified_answer + sources
