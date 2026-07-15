import pytest

from loan_approval_system.loan import (
    DecisionStatus,
    EmploymentStatus,
    LoanApplication,
    LoanApprovalEngine,
)
from loan_approval_system.rules import default_rules


@pytest.fixture
def engine():
    return LoanApprovalEngine(rules=default_rules())


@pytest.fixture
def good_application():
    return LoanApplication(
        applicant_name="Jane Doe",
        annual_income=120000,
        credit_score=760,
        loan_amount=350000,
        property_value=500000,
        term_years=30,
        existing_monthly_debt=800,
        employment_status=EmploymentStatus.FULL_TIME,
    )


def test_approved_for_qualified_applicant(engine, good_application):
    decision = engine.evaluate(good_application)
    assert decision.status is DecisionStatus.APPROVED
    assert decision.interest_rate == pytest.approx(0.055, abs=0.001)
    assert decision.monthly_payment is not None
    assert decision.max_loan_amount is not None


def test_rejected_for_low_credit_score(engine, good_application):
    low_credit = good_application
    # LoanApplication is frozen; recreate with different score
    app = LoanApplication(
        applicant_name=low_credit.applicant_name,
        annual_income=low_credit.annual_income,
        credit_score=500,
        loan_amount=low_credit.loan_amount,
        property_value=low_credit.property_value,
        term_years=low_credit.term_years,
        existing_monthly_debt=low_credit.existing_monthly_debt,
        employment_status=low_credit.employment_status,
    )
    decision = engine.evaluate(app)
    assert decision.status is DecisionStatus.REJECTED
    assert "580" in " ".join(decision.reasons)


def test_rejected_for_unemployment(engine, good_application):
    app = LoanApplication(
        applicant_name=good_application.applicant_name,
        annual_income=good_application.annual_income,
        credit_score=good_application.credit_score,
        loan_amount=good_application.loan_amount,
        property_value=good_application.property_value,
        term_years=good_application.term_years,
        existing_monthly_debt=good_application.existing_monthly_debt,
        employment_status=EmploymentStatus.UNEMPLOYED,
    )
    decision = engine.evaluate(app)
    assert decision.status is DecisionStatus.REJECTED
    assert "unemployed" in " ".join(decision.reasons).lower()


def test_rejected_for_excessive_dti(engine, good_application):
    app = LoanApplication(
        applicant_name=good_application.applicant_name,
        annual_income=good_application.annual_income,
        credit_score=good_application.credit_score,
        loan_amount=900000,
        property_value=1200000,
        term_years=good_application.term_years,
        existing_monthly_debt=4000,
        employment_status=good_application.employment_status,
    )
    decision = engine.evaluate(app)
    assert decision.status is DecisionStatus.REJECTED
    assert "affordable" in " ".join(decision.reasons).lower()


def test_ltv_rate_adjustment(engine, good_application):
    app = LoanApplication(
        applicant_name=good_application.applicant_name,
        annual_income=good_application.annual_income,
        credit_score=good_application.credit_score,
        loan_amount=400000,
        property_value=450000,
        term_years=good_application.term_years,
        existing_monthly_debt=good_application.existing_monthly_debt,
        employment_status=good_application.employment_status,
    )
    decision = engine.evaluate(app)
    if decision.status is DecisionStatus.APPROVED:
        assert decision.interest_rate >= 0.06


def test_invalid_application_raises():
    with pytest.raises(ValueError):
        LoanApplication(
            applicant_name="",
            annual_income=100000,
            credit_score=700,
            loan_amount=300000,
            property_value=400000,
            term_years=30,
        )
