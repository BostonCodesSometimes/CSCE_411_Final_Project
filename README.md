# Automated ORM Uniqueness Constraint Validation

This project checks whether proposed ORM uniqueness constraints are satisfied by a CSV dataset. It compares exact matching with normalized matching (case-insensitive and whitespace-trimmed) to detect duplicate values and invalid combinations of role values.

## Run

Requires Python 3.9+; no third-party packages.

```bash
python validator.py model.json
```

Save results for a report:

```bash
python validator.py model.json --csv-output results/summary.csv
```

Run automated tests:

```bash
python -m unittest discover -s tests -v
```

## Input

- `model.json` describes the proposed ORM uniqueness constraints. `columns` lists the role columns that must be unique together.
- `data/enrollments.csv` contains the example records to validate.
- You can replace these with your own JSON and CSV files using the same format. `data_file` is relative to the model JSON.

The tool validates a *structured representation* of an ORM model's constraints, not an image of a diagram. A failure means the proposed constraint conflicts with the supplied example data; passing does not prove the constraint is logically correct for all possible data. Normalized matching assumes capitalization and outer whitespace are not meaningful.
