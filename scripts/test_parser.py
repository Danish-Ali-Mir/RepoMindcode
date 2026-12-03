
from backend.services.parser import parse_python_file


# Sample crop prediction training pipeline
source_code = '''
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

data = pd.read_csv("Crop_recommendation.csv")

x = data.iloc[:, :-1]
y = data.iloc[:, -1]

x_train, x_test, y_train, y_test = train_test_split(
    x, y, test_size=0.2, random_state=42
)

model = RandomForestClassifier(random_state=42)

model.fit(x_train, y_train)

print("Accuracy:", model.score(x_test, y_test))

joblib.dump(model, "crop_model.joblib")
'''


# Parse the Python file
parsed_items = parse_python_file(
    "train_model.py",
    source_code
)


print("\nRepoMindcode Parser Test")
print("=" * 50)


# Display extracted code structures
for index, item in enumerate(parsed_items, start=1):

    print(f"\nItem {index}")
    print("-" * 40)

    print("Type:", item["type"])
    print("Name:", item["name"])
    print("File:", item["file_path"])

    # Display extracted function and method calls
    print("Calls:", item.get("calls", []))

    print("\nCode:")
    print(item["code"])


# Display summary
print("\n" + "=" * 50)
print("Parser Summary")
print("=" * 50)

print("Total parsed items:", len(parsed_items))

for item_type in ["import", "function", "class", "module"]:

    count = sum(
        1 for item in parsed_items
        if item["type"] == item_type
    )

    print(f"Total {item_type}s:", count)


print("\nParser test completed!")
