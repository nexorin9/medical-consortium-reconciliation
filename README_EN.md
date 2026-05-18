# Medical Consortium Horizontal Fee Reconciliation Engine

A tool for generating horizontal discrepancy ledgers of fee detail data among members of a medical consortium (county-level hospitals, township health centers, community health service centers). Automatically calculates fee attribution based on a configurable rule library, and outputs draft appeal materials submittable to the medical insurance office or health commission.

## Core Features

- **Data Loading Layer**: Supports JSON/YAML format for member data, expense details, patient flow, and rule configuration
- **Rule Engine Layer**: Configurable fee attribution rules (by service category, first-visit attribution, referral attribution, etc.)
- **Discrepancy Calculation Layer**: Automatically calculates allocated vs. actually recorded amounts for each member, marking dispute levels
- **Appeal Draft Generation**: Large discrepancy items (>5%) automatically generate appeal explanations (LLM assistance optional)
- **Rich CLI Display**: Color-formatted reports with tables, trend charts, and TOP lists
- **Multi-format Export**: Supports CLI/CSV/JSON output

## Directory Structure

```
medical-consortium-reconciliation/
├── README.md
├── .gitignore
├── buymeacoffee.png
├── requirements.txt
├── data/
│   ├── sample_members.json      # Medical consortium member mock data
│   ├── sample_expenses.json     # Expense detail mock data
│   ├── sample_patient_flow.json # Patient flow mock data
│   ├── rules.yaml               # Fee attribution rule configuration
│   └── config.yaml              # Project configuration file
├── src/
│   ├── __init__.py
│   ├── data_models.py           # Data models
│   ├── data_loader.py           # Data loading module
│   ├── rule_engine.py           # Rule engine
│   ├── reconciliation.py         # Reconciliation core algorithm
│   ├── appeal_draft.py          # Appeal draft generation
│   ├── cli.py                   # CLI main entry
│   ├── rich_report.py           # Rich color report generation
│   ├── csv_exporter.py          # CSV export
│   └── ascii_art.py             # ASCII art banner
├── tests/
│   ├── conftest.py
│   ├── test_data_loader.py
│   ├── test_rule_engine.py
│   ├── test_reconciliation.py
│   ├── test_rich_report.py
│   ├── test_csv_exporter.py
│   └── test_integration.py
└── docs/
    └── demo_script.md           # Demo script
```

## Installation

Requires Python 3.8+

```bash
pip install -r requirements.txt
```

## Quick Start

### Prepare Data Files

Sample data is provided in the `data/` directory:

- `sample_members.json` - Medical consortium members (3-5)
- `sample_expenses.json` - Expense details (30-50 records)
- `sample_patient_flow.json` - Patient flow
- `rules.yaml` - Fee attribution rules

### Run Reconciliation

```bash
# CLI color report
python -m src.cli --expenses data/sample_expenses.json --rules data/rules.yaml --format cli

# Export CSV
python -m src.cli --expenses data/sample_expenses.json --rules data/rules.yaml --output result.csv --format csv

# JSON format output
python -m src.cli --expenses data/sample_expenses.json --rules data/rules.yaml --format json
```

### Filtering and Pagination

```bash
# Show only items with discrepancy >5%
python -m src.cli --expenses data/sample_expenses.json --rules data/rules.yaml --min-discrepancy 5

# Show only specific member
python -m src.cli --expenses data/sample_expenses.json --rules data/rules.yaml --member county_hospital_001

# Show TOP 10 discrepancies
python -m src.cli --expenses data/sample_expenses.json --rules data/rules.yaml --top 10
```

### LLM Appeal Draft (Optional)

```bash
# After setting environment variable, large discrepancies will automatically use LLM to generate appeal explanations
export ANTHROPIC_API_KEY=your_api_key_here
python -m src.cli --expenses data/sample_expenses.json --rules data/rules.yaml --format cli
```

## Environment Variables

| Variable | Description | Required |
|------|------|------|
| ANTHROPIC_API_KEY | Anthropic API Key, used for LLM appeal draft generation | No (optional) |

## Testing

```bash
pytest tests/ -v
```

## Project Background

Medical consortia (Healthcare Community) are important carriers for promoting tiered diagnosis and treatment, led by county-level hospitals and jointly formed with township health centers and community health service centers. In actual operations, fee settlement discrepancies frequently occur among members, requiring manual verification and appeals. This tool aims to automate this process and reduce the workload of medical insurance offices and information departments.