# Loan Approval System

A Python command-line loan approval system that demonstrates the impact of prompt engineering on AI-generated code.

The project contains three prompt examples:
- `prompts/minimal_prompt.txt`
- `prompts/detailed_prompt.txt`
- `prompts/contextual_prompt.txt`

The final source code was generated from the **contextual prompt**, which references existing files and method signatures.

## Project Structure

```text
loan_approval_system/
├── loan_approval_system/
│   ├── __init__.py
│   ├── loan.py          # Data model and LoanApprovalEngine
│   ├── rules.py         # Underwriting rules
│   ├── app.py           # CLI entry point
│   └── sample_data.json # Example application
├── tests/
│   └── test_loan.py     # pytest unit tests
├── prompts/             # Prompt comparison examples
├── docs/                # Prompt comparison and observations
├── requirements.txt
└── README.md
```

## Installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Running the CLI

```powershell
# Use the bundled sample data
python -m loan_approval_system.app

# Use a custom JSON file
python -m loan_approval_system.app --data path\to\application.json --json
```

## Running Tests

```powershell
python -m pytest
```

## Example Decision

```text
Decision: approved
Interest rate: 5.5000%
Monthly payment: $1,987.26
Max affordable loan: $616,426.17
Reasons: Excellent credit: rate reduced by 0.5%, Loan approved
```

## Prompt Comparison

See `docs/prompt_comparison.md` for a side-by-side comparison of the minimal, detailed, and contextual prompts, plus observations on AI assumptions and accuracy.
