
from backend.services.parser import parse_python_file
from backend.services.chunker import create_chunks


source_code = '''
def calculate():
    print("Line 1")
    print("Line 2")
    print("Line 3")
    print("Line 4")
    print("Line 5")
    print("Line 6")
    print("Line 7")
    print("Line 8")
    print("Line 9")
    print("Line 10")
'''

parsed_items = parse_python_file(
    "calculator.py",
    source_code
)

chunks = create_chunks(
    parsed_items,
    repository="RepoMindcode",
    max_chunk_size=60,
    overlap=2
)

print("Total chunks:", len(chunks))

for index, chunk in enumerate(chunks, start=1):
    print(f"\nChunk {index}")
    print("Content:", chunk["content"])
    print("Metadata:", chunk["metadata"])
    print("-" * 40)
