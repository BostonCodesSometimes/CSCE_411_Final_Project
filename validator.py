import argparse
import csv
import json
import time
from pathlib import Path

def load_inputs(model_path):
    model_path = Path(model_path)
    with model_path.open(encoding="utf-8") as file:
        model = json.load(file)
    data_path = model_path.parent / model["data_file"]
    with data_path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        headers = reader.fieldnames or []
        rows = list(reader)
    for constraint in model["constraints"]:
        columns = constraint["columns"]
        if not columns:
            raise ValueError(f"Constraint '{constraint['name']}' has no columns")
        missing = [column for column in columns if column not in headers]
        if missing:
            raise ValueError(
                f"Constraint '{constraint['name']}' uses missing columns: {missing}"
            )
    return model, rows

def find_duplicates(rows, columns, normalize=False):
    seen = {}
    duplicates = []
    for line_number, row in enumerate(rows, start=2):  # Header is line 1
        values = [row[column] for column in columns]
        if normalize:
            values = [value.strip().casefold() for value in values]
        key = tuple(values)
        if key in seen:
            duplicates.append((seen[key], line_number))
        else:
            seen[key] = line_number
    return duplicates

def validate(model, rows, method):
    results = []
    start = time.perf_counter()
    for constraint in model["constraints"]:
        duplicates = find_duplicates(
            rows, constraint["columns"], normalize=(method == "normalized"))
        results.append({
            "constraint": constraint["name"],
            "columns": constraint["columns"],
            "valid": not duplicates,
            "duplicates": duplicates,})
    duration_ms = (time.perf_counter() - start) * 1000
    return results, duration_ms

def main():
    parser = argparse.ArgumentParser(description="Validate ORM uniqueness constraints")
    parser.add_argument("model", help="JSON file containing data_file and constraints")
    parser.add_argument(
        "--method", choices=("exact", "normalized", "both"), default="both")
    parser.add_argument("--csv-output", help="Optional path to save summary results")
    args = parser.parse_args()
    try:
        model, rows = load_inputs(args.model)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        parser.error(str(error))
    methods = ["exact", "normalized"] if args.method == "both" else [args.method]
    summary = []
    print(f"Model: {model.get('name', 'Unnamed ORM Model')}")
    print(f"Rows: {len(rows)} | Constraints: {len(model['constraints'])}")
    for method in methods:
        results, duration_ms = validate(model, rows, method)
        print(f"\n{method.upper()} MATCHING ({duration_ms:.3f} ms)")
        for result in results:
            status = "PASS" if result["valid"] else "FAIL"
            pairs = ", ".join(f"{a}->{b}" for a, b in result["duplicates"])
            print(
                f"  {status}: {result['constraint']} {result['columns']}"
                f" | duplicates: {len(result['duplicates'])}"
                + (f" | CSV lines: {pairs}" if pairs else ""))
            summary.append({
                "method": method,
                "constraint": result["constraint"],
                "valid": result["valid"],
                "duplicate_count": len(result["duplicates"]),
                "elapsed_ms": f"{duration_ms:.3f}",})

    if args.csv_output:
        output_path = Path(args.csv_output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=summary[0].keys())
            writer.writeheader()
            writer.writerows(summary)
        print(f"\nSummary saved to {output_path}")

if __name__ == "__main__":
    main()
