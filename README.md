# Survey Data Quality Toolkit

A small, reproducible Python tool for checking survey CSV exports before analysis. It separates missing values, invalid values and duplicate identifiers, and produces a JSON issue log and browser-readable HTML report.

## Quick start
Python 3.11+; no external packages required.

```sh
python audit.py data/demo.csv data/schema.json --out reports
python -m unittest discover -s tests -v
```

Open `reports/audit.html` in a browser. The included eight-record dataset is synthetic and deliberately contains four records with issues. No real participant data are included. The `docs/index.html` file is the generated demonstration report; it can be served via GitHub Pages after enabling Pages from the main branch `/docs` directory.

## Validation rules
Define fields in a JSON schema, marking required fields and optional numeric types, ranges and allowed choices. Set `unique_key` to flag subsequent occurrences of a nonempty identifier. Optional missing values are counted but not flagged as errors. Record numbers refer to CSV data rows, not physical lines.

## Limitations
This starter tool does not validate skip logic, consent-based eligibility, survey weighting, measurement validity or cross-field consistency. It does not repair data. Run on a secure local system; do not publish confidential input or identifiable issue reports. Review the schema and flagged records before analysis. The example range and response options are illustrative, not a validated questionnaire.

## Engineering practices
- CLI and reusable audit function
- Explicit schema and deterministic reports
- Unit tests and GitHub Actions configuration
- Synthetic demonstration data and static HTML report

Status: portfolio prototype, not production or clinical software. Created with AI coding assistance; review and understand the code before publishing or extending it.
