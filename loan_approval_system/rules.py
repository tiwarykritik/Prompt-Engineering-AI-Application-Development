"""Underwriting rules used by the loan approval engine."""
from loan_approval_system.loan import EmploymentStatus, LoanApplication, RuleResult


def minimum_credit_score_rule(application: LoanApplication) -> RuleResult:
    """Reject applications with a credit score below the minimum threshold."""
    if application.credit_score < 580:
        return RuleResult(
            passed=False,
            message=f"Credit score {application.credit_score} is below the 580 minimum",
            rate_adjustment=0.0,
        )
    if application.credit_score >= 750:
        adjustment = -0.005
        message = "Excellent credit: rate reduced by 0.5%"
    elif application.credit_score >= 650:
        adjustment = -0.0025
        message = "Good credit: rate reduced by 0.25%"
    else:
        adjustment = 0.0
        message = "Credit score meets minimum requirement"
    return RuleResult(passed=True, message=message, rate_adjustment=adjustment)


def employment_status_rule(application: LoanApplication) -> RuleResult:
    """Reject unemployed applicants and adjust the rate for self-employed risk."""
    if application.employment_status is EmploymentStatus.UNEMPLOYED:
        return RuleResult(
            passed=False,
            message="Applicant is unemployed",
            rate_adjustment=0.0,
        )
    if application.employment_status is EmploymentStatus.SELF_EMPLOYED:
        return RuleResult(
            passed=True,
            message="Self-employed applicant: rate increased by 0.25%",
            rate_adjustment=0.0025,
        )
    return RuleResult(
        passed=True,
        message="Employment status verified",
        rate_adjustment=0.0,
    )


def loan_to_value_rule(application: LoanApplication) -> RuleResult:
    """Adjust the rate based on loan-to-value ratio; outright rejection is handled by the engine."""
    ltv = application.loan_amount / application.property_value
    if ltv > 0.90:
        return RuleResult(
            passed=False,
            message=f"LTV {ltv:.2%} is above the 90% hard limit",
            rate_adjustment=0.0,
        )
    if ltv > 0.80:
        return RuleResult(
            passed=True,
            message=f"High LTV {ltv:.2%}: rate increased by 0.5%",
            rate_adjustment=0.005,
        )
    return RuleResult(
        passed=True,
        message=f"LTV {ltv:.2%} is acceptable",
        rate_adjustment=0.0,
    )


def default_rules():
    """Return the default rule set used by the engine."""
    return [
        minimum_credit_score_rule,
        employment_status_rule,
        loan_to_value_rule,
    ]
