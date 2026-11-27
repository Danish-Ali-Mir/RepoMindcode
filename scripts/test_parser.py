
from backend.services.parser import parse_python_file


source_code = '''
import pandas as pd
from sklearn.linear_model import LinearRegression

class Calculator:
    """A simple calculator class."""

    def add(self, a, b):
        """Add two numbers."""
        return a + b

def multiply(a, b):
    """Multiply two numbers."""
    return a * b
'''


result = parse_python_file("calculator.py", source_code)

print("Total items:", len(result))
print("Detected types:", [item["type"] for item in result])

for item in result:
    print("\nType:", item["type"])
    print("Name:", item["name"])

    if "docstring" in item:
        print("Docstring:", item["docstring"])

    print("Code:", item["code"])
    print("-" * 40)
