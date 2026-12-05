import argparse
import csv
import json
import random
import statistics
import time
from pathlib import Path
from src.validator import find_duplicates

COLUMNS = ["RecordID", "StudentID", "CourseID"]
KEY = ["StudentID", "CourseID"]

def make_dataset(size, noise_rate, seed=411):
    rng = random.Random(seed)
    count = round(size * 0.20)
    originals = [
        {"RecordID": str(i + 1), "StudentID": f"ST{i+1:06d}",
         "CourseID": "CSCE411" if i % 2 == 0 else "CSCE423"}
        for i in range(size - count)]
    rows = originals.copy()
    truth = set()
    for i, original in enumerate(rng.sample(originals, count)):
        noisy = rng.random() < noise_rate
        student = original["StudentID"]
        course = original["CourseID"]
        rows.append({"RecordID": str(len(rows) + 1),
                     "StudentID": f" {student.lower()} " if noisy else student,
                     "CourseID": f" {course.lower()} " if noisy else course})
        truth.add(len(rows) + 1)  # CSV header counts as line 1
    return rows, truth

def evaluate(rows, truth, method, repeats=5):
    durations = []
    for _ in range(repeats):
        start = time.perf_counter()
        matches = find_duplicates(rows, KEY, normalize=(method == "normalized"))
        durations.append((time.perf_counter() - start) * 1000)
    found = {duplicate_line for _, duplicate_line in matches}
    tp = len(found & truth)
    fp = len(found - truth)
    fn = len(truth - found)
    return {"method": method, "expected_duplicates": len(truth),
            "detected_duplicates": len(found), "true_positives": tp,
            "false_positives": fp, "false_negatives": fn,
            "precision": round(tp / (tp + fp), 3) if tp + fp else 0.0,
            "recall": round(tp / (tp + fn), 3) if tp + fn else 1.0,
            "median_elapsed_ms": round(statistics.median(durations), 3)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", type=int, nargs="+", default=[100, 1000, 5000])
    parser.add_argument("--noise-rates", type=float, nargs="+", default=[0, 0.5, 1])
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--seed", type=int, default=411)
    parser.add_argument("--output", default="results/benchmark.csv")
    parser.add_argument("--save-data", action="store_true")
    args = parser.parse_args()
    if args.repeats < 1 or any(n < 5 for n in args.sizes):
        parser.error("repeats must be >= 1 and dataset sizes must be >= 5")
    if any(not 0 <= rate <= 1 for rate in args.noise_rates):
        parser.error("noise rates must be between 0 and 1")
    results = []
    for size in args.sizes:
        for noise in args.noise_rates:
            rows, truth = make_dataset(size, noise, args.seed)
            dataset = f"enrollments_{size}_noise_{int(noise * 100)}.csv"
            if args.save_data:
                path = Path("data/generated") / dataset
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("w", encoding="utf-8", newline="") as file:
                    writer = csv.DictWriter(file, fieldnames=COLUMNS)
                    writer.writeheader()
                    writer.writerows(rows)
                model = {
                    "name": f"Generated enrollment model, {size} rows / {noise:.0%} noise",
                    "data_file": dataset,
                    "constraints": [
                        {"name": "Unique record ID", "columns": ["RecordID"]},
                        {"name": "One record per student-course pair", "columns": KEY},],}
                model_path = path.with_suffix(".json")
                with model_path.open("w", encoding="utf-8") as file:
                    json.dump(model, file, indent=2)
            for method in ("exact", "normalized"):
                metrics = evaluate(rows, truth, method, args.repeats)
                results.append({"rows": size, "noise_rate": noise,
                                "dataset": dataset, **metrics})
                print(f"{size:>5} rows | noise {noise:>4.0%} | {method:<10} | "
                      f"found {metrics['detected_duplicates']:>4}/"
                      f"{metrics['expected_duplicates']:<4} | "
                      f"recall {metrics['recall']:.3f} | "
                      f"time {metrics['median_elapsed_ms']:.3f} ms")
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    print(f"\nResults saved to {output}")

if __name__ == "__main__":
    main()
