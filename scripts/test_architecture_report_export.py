
import json

from pathlib import Path

from backend.services.architecture_report_service import (
    generate_architecture_report,
    export_architecture_report
)


REPOSITORY = "Danish-Ali-Mir/Machine-Learning-Projects"


def main():

    print("=" * 60)
    print("TESTING ARCHITECTURE REPORT EXPORT")
    print("=" * 60)

    report = generate_architecture_report(REPOSITORY)

    exported_files = export_architecture_report(report)

    print("\nVERIFYING EXPORTED FILES")
    print("-" * 60)

    for file_format, file_path in exported_files.items():

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(file_path)

        print(f"{file_format.upper()}: {path}")
        print(f"File size: {path.stat().st_size} bytes")

    with open(exported_files["json"], "r", encoding="utf-8") as file:
        loaded_report = json.load(file)

    assert loaded_report["repository"] == REPOSITORY

    with open(exported_files["markdown"], "r", encoding="utf-8") as file:
        markdown = file.read()

    assert "# Repository Architecture Report" in markdown
    assert "Architecture Insights" in markdown

    print("\nJSON and Markdown validation successful!")
    print("ARCHITECTURE REPORT EXPORT TEST PASSED!")


if __name__ == "__main__":
    main()
