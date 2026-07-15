# Prompt Comparison & Observations

## Prompts

### 1. Minimal prompt

**File:** `prompts/minimal_prompt.txt`

```text
Write a loan approval system.
```

**Expected output behavior**
- Likely returns a small, incomplete script or pseudocode.
- AI has to assume: programming language, data structures, rules, thresholds, input/output format, error handling, and testing.
- Output tends to be inconsistent across runs and often omits unit tests or a CLI.

**Observed assumptions**
- Assumes Python by default because of the current chat context.
- No validation, no amortization math, no explicit LTV/DTI calculations.
- Hard-codes arbitrary thresholds without being asked.
- No file structure or packaging.

---

### 2. Detailed prompt

**File:** `prompts/detailed_prompt.txt`

**What changed:**
- Specifies Python 3, CLI, OOP, dataclasses, type hints.
- Lists fields and business rules (credit score, DTI, LTV, employment).
- Requests pytest tests and sample JSON.

**Expected output behavior**
- Much more complete and consistent.
- Still may make small assumptions: exact class names, where to place files, how to compute DTI when the interest rate is not yet known, how to handle rate adjustments.
- Can still drift: e.g., the engine may mix rule logic with hard-coded checks, or use a different formula for max affordable loan.

**Observed assumptions**
- Better alignment with requested behavior.
- Still has to guess the code structure, module names, and the boundary between rules and engine.
- Some details (e.g., interest-rate adjustments for self-employment) are left to the model's interpretation.

---

### 3. Contextual prompt

**File:** `prompts/contextual_prompt.txt`

**What changed:**
- References existing files (`loan.py`, `rules.py`, `tests/test_loan.py`).
- Names existing classes (`LoanApplication`, `LoanApprovalEngine`, `LoanDecision`, `RuleResult`, `Rule`).
- Provides exact signatures and package import path (`loan_approval_system`).
- Tells the model to implement specific functions and not rename modules or change signatures.

**Expected output behavior**
- Produces code that plugs into the existing architecture with minimal changes.
- Keeps rule logic isolated from the engine, uses the `Rule` protocol, and adds tests to the existing file.
- Reduces hallucination of class names and file paths.

---

## Observations on AI Assumptions and Accuracy

| Dimension | Minimal | Detailed | Contextual |
|-----------|---------|----------|------------|
| **Language / runtime** | Must be guessed (often Python) | Specified by user | Specified by context |
| **Module structure** | Unstable, often a single file | Better, but still guessed | Locked to existing files |
| **Class / function names** | Arbitrary | More consistent | Matches existing codebase |
| **Business-rule accuracy** | High hallucination | Reasonable, may drift | Follows explicit contracts |
| **Tests included** | Rare | Usually included | Aligned with existing tests |
| **Integration** | Manual rewrite needed | Some cleanup needed | Mostly ready to run |

### Key takeaways

- **Context is the strongest accuracy lever.** Pointing to files, methods, and existing contracts removes the largest source of ambiguity.
- **Detailed prompts are necessary but not sufficient.** They constrain the task but still leave room for the model to invent module names or mix concerns.
- **Minimal prompts maximize assumptions.** The model may choose a language, a UI, and a rule set that do not match the user's intent.
- **Contextual prompts improve reliability.** The generated code in this project was produced with the contextual prompt and required only minor clean-up to run.

### Notable AI behaviors observed

- **Threshold guessing:** With a minimal prompt, the model invents credit-score and DTI thresholds.
- **Order-of-evaluation issues:** With a detailed prompt, the model may compute DTI using a payment based on the base rate and then add rate adjustments, leading to subtle inaccuracies.
- **Boundary confusion:** Without existing file references, the model may merge rules into the engine or put CLI logic inside `LoanApprovalEngine`.
- **Package hygiene:** Contextual prompts preserve import paths and package conventions, making the output runnable without moving files.
