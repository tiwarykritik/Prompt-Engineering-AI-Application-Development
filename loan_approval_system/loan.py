"""Core loan-application data model and approval engine."""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, List, Protocol


class EmploymentStatus(Enum):
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    SELF_EMPLOYED = "self_employed"
    UNEMPLOYED = "unemployed"


class DecisionStatus(Enum):
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass(frozen=True)
class LoanApplication:
    """A single loan application."""

    applicant_name: str
    annual_income: float
    credit_score: int
    loan_amount: float
    property_value: float
    term_years: int
    existing_monthly_debt: float = 0.0
    employment_status: EmploymentStatus = EmploymentStatus.FULL_TIME

    def __post_init__(self):
        if not self.applicant_name or not self.applicant_name.strip():
            raise ValueError("applicant_name is required")
        if self.annual_income <= 0:
            raise ValueError("annual_income must be positive")
        if self.credit_score < 300 or self.credit_score > 850:
            raise ValueError("credit_score must be between 300 and 850")
        if self.loan_amount <= 0:
            raise ValueError("loan_amount must be positive")
        if self.property_value <= 0:
            raise ValueError("property_value must be positive")
        if self.term_years <= 0:
            raise ValueError("term_years must be positive")
        if self.existing_monthly_debt < 0:
            raise ValueError("existing_monthly_debt cannot be negative")


@dataclass(frozen=True)
class RuleResult:
    """Outcome of a single underwriting rule."""

    passed: bool
    message: str
    rate_adjustment: float = 0.0


class Rule(Protocol):
    """Callable rule for a LoanApplication."""

    def __call__(self, application: LoanApplication) -> RuleResult:
        ...


@dataclass(frozen=True)
class LoanDecision:
    """Final decision produced by the engine."""

    status: DecisionStatus
    interest_rate: float | None
    max_loan_amount: float | None
    monthly_payment: float | None
    reasons: List[str] = field(default_factory=list)

    def to_dict(self):
        return {
            "status": self.status.value,
            "interest_rate": self.interest_rate,
            "max_loan_amount": round(self.max_loan_amount, 2) if self.max_loan_amount is not None else None,
            "monthly_payment": round(self.monthly_payment, 2) if self.monthly_payment is not None else None,
            "reasons": self.reasons,
        }


class LoanApprovalEngine:
    """Approves or rejects a loan application using rule-based underwriting."""

    def __init__(
        self,
        rules: List[Rule] | None = None,
        base_rate: float = 0.06,
        max_dti: float = 0.43,
        max_ltv: float = 0.90,
    ):
        self.rules = rules or []
        self.base_rate = base_rate
        self.max_dti = max_dti
        self.max_ltv = max_ltv

    @staticmethod
    def monthly_payment(principal: float, annual_rate: float, term_years: int) -> float:
        """Amortized monthly payment for a fixed-rate loan."""
        if principal <= 0 or term_years <= 0:
            return 0.0
        if annual_rate <= 0:
            return principal / (term_years * 12)
        r = annual_rate / 12.0
        n = term_years * 12
        return principal * r / (1.0 - math.pow(1.0 + r, -n))

    @staticmethod
    def max_loan_from_payment(monthly_payment: float, annual_rate: float, term_years: int) -> float:
        """Maximum principal for a given affordable monthly payment."""
        if monthly_payment <= 0 or term_years <= 0:
            return 0.0
        if annual_rate <= 0:
            return monthly_payment * term_years * 12
        r = annual_rate / 12.0
        n = term_years * 12
        return monthly_payment * (1.0 - math.pow(1.0 + r, -n)) / r

    def evaluate(self, application: LoanApplication) -> LoanDecision:
        """Run every rule and return an approve/reject decision."""
        reasons: List[str] = []
        interest_rate = self.base_rate

        for rule in self.rules:
            result = rule(application)
            if not result.passed:
                reasons.append(result.message)
                return LoanDecision(
                    status=DecisionStatus.REJECTED,
                    interest_rate=None,
                    max_loan_amount=None,
                    monthly_payment=None,
                    reasons=reasons,
                )
            interest_rate += result.rate_adjustment
            if result.rate_adjustment:
                reasons.append(result.message)

        # LTV hard cap (if not caught by a rule)
        ltv = application.loan_amount / application.property_value
        if ltv > self.max_ltv:
            reasons.append(f"LTV {ltv:.2%} exceeds maximum {self.max_ltv:.0%}")
            return LoanDecision(
                status=DecisionStatus.REJECTED,
                interest_rate=None,
                max_loan_amount=None,
                monthly_payment=None,
                reasons=reasons,
            )

        # Affordability based on the final interest rate
        monthly_income = application.annual_income / 12.0
        max_total_monthly_debt = monthly_income * self.max_dti
        max_new_payment = max_total_monthly_debt - application.existing_monthly_debt

        if max_new_payment <= 0:
            reasons.append(
                "Existing monthly debt already exceeds the maximum allowable DTI"
            )
            return LoanDecision(
                status=DecisionStatus.REJECTED,
                interest_rate=None,
                max_loan_amount=None,
                monthly_payment=None,
                reasons=reasons,
            )

        max_loan = self.max_loan_from_payment(max_new_payment, interest_rate, application.term_years)

        if application.loan_amount > max_loan:
            reasons.append(
                f"Requested loan of ${application.loan_amount:,.2f} exceeds the "
                f"affordable amount of ${max_loan:,.2f} at the offered rate"
            )
            return LoanDecision(
                status=DecisionStatus.REJECTED,
                interest_rate=None,
                max_loan_amount=max_loan,
                monthly_payment=None,
                reasons=reasons,
            )

        payment = self.monthly_payment(application.loan_amount, interest_rate, application.term_years)
        reasons.append("Loan approved")
        return LoanDecision(
            status=DecisionStatus.APPROVED,
            interest_rate=round(interest_rate, 4),
            max_loan_amount=round(max_loan, 2),
            monthly_payment=round(payment, 2),
            reasons=reasons,
        )
