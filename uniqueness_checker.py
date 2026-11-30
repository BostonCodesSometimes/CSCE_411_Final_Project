
import csv
import argparse


def check_uniqueness(rows, columns, normalize=False):
    seen = {}
    violations = []

    for row_number, row in enumerate(rows, start=2):
        values = [row[column] for column in columns]

        if normalize:
            values = [value.strip().casefold() for value in values]

        key = tuple(values)

        if key in seen:
            violations.append((seen[key], row_number))
        else:
            seen[key] = row_number

    return violations


def main():
    parser = argparse.ArgumentParser(
        description="Validate ORM uniqueness constraints in CSV data."
    )
    parser.add_argument("file", help="Path to CSV dataset")
    parser.add_argument(
        "--columns",
        nargs="+",
        required=True,
        help="Columns forming a uniqueness constraint"
    )
    args = parser.parse_args()

    with open(args.file, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames or []
        rows = list(reader)

    for column in args.columns:
        if column not in columns:
            parser.error(f"Column '{column}' not found in CSV")

    for method, normalize in [
        ("Exact Matching", False),
        ("Normalized Matching", True)
    ]:
        violations = check_uniqueness(rows, args.columns, normalize)

        print(f"\n{method}")
        print(f"Violations detected: {len(violations)}")

        for first, duplicate in violations:
            print(f"  Duplicate at row {duplicate} (matches row {first})")


if __name__ == "__main__":
    main()
