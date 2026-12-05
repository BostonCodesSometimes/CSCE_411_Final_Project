import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
rows = []

with open("results/benchmark.csv", encoding="utf-8", newline="") as file:
    for row in csv.DictReader(file):
        row["rows"] = int(row["rows"])
        row["noise_rate"] = float(row["noise_rate"])
        row["recall"] = float(row["recall"])
        row["detected_duplicates"] = int(row["detected_duplicates"])
        row["expected_duplicates"] = int(row["expected_duplicates"])
        row["median_elapsed_ms"] = float(row["median_elapsed_ms"])
        rows.append(row)

output = Path("results/figures")
output.mkdir(parents=True, exist_ok=True)

# fig 1: recall vs. noise rate for 1,000 rows
plt.figure(figsize=(7, 4.5))
for method in ("exact", "normalized"):
    subset = sorted((r for r in rows if r["rows"] == 1000 and r["method"] == method),
                    key=lambda r: r["noise_rate"])
    plt.plot([r["noise_rate"] * 100 for r in subset],
             [r["recall"] * 100 for r in subset], marker="o", label=method.title())
plt.xlabel("Duplicates with altered case / whitespace (%)")
plt.ylabel("Recall (%)")
plt.title("Duplicate detection vs. text variation (1,000 rows)")
plt.ylim(-5, 105)
plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()
plt.savefig(output / "fig1_recall_vs_noise.png", dpi=180)
plt.close()

# fig 2: run-time comparison by dataset size at 0% variation.
plt.figure(figsize=(7, 4.5))
for method in ("exact", "normalized"):
    subset = sorted((r for r in rows if r["noise_rate"] == 0 and r["method"] == method),
                    key=lambda r: r["rows"])
    plt.plot([r["rows"] for r in subset],
             [r["median_elapsed_ms"] for r in subset], marker="o", label=method.title())
plt.xlabel("Number of records")
plt.ylabel("Median processing time (ms)")
plt.title("Validation run time vs. dataset size")
plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()
plt.savefig(output / "fig2_runtime_vs_size.png", dpi=180)
plt.close()

# fig 3: absolute number of detected vs. known duplicates.
plt.figure(figsize=(7, 4.5))
for method in ("exact", "normalized"):
    subset = sorted((r for r in rows if r["rows"] == 1000 and r["method"] == method),
                    key=lambda r: r["noise_rate"])
    plt.plot([r["noise_rate"] * 100 for r in subset],
             [r["detected_duplicates"] for r in subset], marker="o", label=method.title())
plt.axhline(200, linestyle="--", label="Actual duplicates")
plt.xlabel("Duplicates with altered case / whitespace (%)")
plt.ylabel("Duplicates detected")
plt.title("Detected vs. actual duplicate records (1,000 rows)")
plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()
plt.savefig(output / "fig3_detection_counts.png", dpi=180)
plt.close()

print(f"Three figures saved to {output}")
