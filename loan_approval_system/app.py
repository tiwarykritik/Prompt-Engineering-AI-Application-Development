"""CLI entry point for the loan approval system."""
import argparse
import json
import sys
from pathlib import Path

from loan_approval_system.loan import DecisionStatus, EmploymentStatus, LoanApplication
from loan_approval_system.rules import default_rules
from loan_approval_system.loan import LoanApprovalEngine


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def run_from_dict(data: dict) -> dict:
    application = LoanApplication(
        applicant_name=data["applicant_name"],
        annual_income=data["annual_income"],
        credit_score=data["credit_score"],
        loan_amount=data["loan_amount"],
        property_value=data["property_value"],
        term_years=data["term_years"],
        existing_monthly_debt=data.get("existing_monthly_debt", 0.0),
        employment_status=EmploymentStatus(data.get("employment_status", "full_time")),
    )
    engine = LoanApprovalEngine(rules=default_rules())
    decision = engine.evaluate(application)
    return decision.to_dict()


def main():
    parser = argparse.ArgumentParser(description="Loan Approval System")
    parser.add_argument(
        "--data",
        type=Path,
        help="Path to a JSON file containing application data",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print the decision as JSON",
    )
    args = parser.parse_args()

    if not args.data:
        default_path = Path(__file__).parent / "sample_data.json"
        if default_path.exists():
            args.data = default_path
        else:
            parser.error("--data is required when sample_data.json is not present")

    data = load_json(args.data)
    result = run_from_dict(data)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Decision: {result['status']}")
        if result["interest_rate"] is not None:
            print(f"Interest rate: {result['interest_rate']:.4%}")
            print(f"Monthly payment: ${result['monthly_payment']:,.2f}")
            print(f"Max affordable loan: ${result['max_loan_amount']:,.2f}")
        print(f"Reasons: {', '.join(result['reasons'])}")

    return 0 if result["status"] == DecisionStatus.APPROVED.value else 1


if __name__ == "__main__":
    sys.exit(main())
