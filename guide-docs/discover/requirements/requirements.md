# Requirements - Module 4: decide_claim()

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or needs manager review, using three financial rules applied in pure Python code with no AI, file access, database, or system clock.

## Functional Requirements

### FR-1: Check meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. The limits come from `rules["meal_limit"]`, a dict mapping grade strings ("1", "2", "3") to rupee amounts (1500.0, 2000.0, 2500.0). A claim at exactly the limit passes. A claim one rupee over goes to manager review. If the grade is empty or not in the dict, there's no known limit, so it goes to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR-2: Check the 30-day deadline (FIN-003)
The expense date must be at most `rules["max_age_days"]` calendar days before `today` (inclusive). Parse `claim["expense_date"]` from string (YYYY-MM-DD) to `datetime.date` and compare as dates, never as text. An expense exactly 30 days old passes; 31 days old is refused with decided_by "FIN-003".

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR-3: Check for duplicate claims (FIN-008)
Refuse if any claim in `earlier_claims` has the same vendor and expense_date as the current claim. Vendors match ignoring capitals and extra spaces: lowercase both, trim leading/trailing spaces, and collapse runs of internal spaces to one. Build a set of `(normalized_vendor, date)` pairs from `earlier_claims` once at the start, so each duplicate check is a single set lookup (efficient even with many earlier claims). If a duplicate is found, refuse with decided_by "FIN-008". If both the deadline (FIN-003) and duplicate (FIN-008) checks fail, duplicate wins: return "FIN-008".

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`.

### FR-4: Return the decision and audit trail
Return a dict with three keys:
- `"decision"`: "approved" only if all three rules pass, "refused" if FIN-003 or FIN-008 fails (duplicate wins), or "manager_review" if the meal limit fails or is unknown.
- `"decided_by"`: "AUTO-001" for approved, "FIN-003" or "FIN-008" for refused (duplicate wins if both fail), or "" for manager review.
- `"checks"`: a list of three dicts in order (FIN-001, FIN-003, FIN-008), each with `rule_id`, `name`, `checked` (what was compared, as a human-readable string), and `passed` (True/False).

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`.

## Guardrails

### GR-1: Pure function
`decide_claim()` makes no AI call, reads no files, accesses no database, and reads no system clock. Everything it needs arrives as arguments. This makes it easy to test and impossible to fool with prompt injection or manipulated data at decision time.

**How enforced:** The function signature takes all inputs as arguments. The implementation uses only standard library date parsing and set operations.

### GR-2: Fail-safe to manager review
Anything not clearly fine goes to "manager_review", never to "approved". Examples: amount over the limit, grade not in the rules, any unexpected data. Only a claim that passes all three checks becomes "approved".

**How enforced:** The decision logic checks all three rules. If any check fails in a way that doesn't trigger a refusal (e.g., over limit, unknown grade), the decision is "manager_review".

### GR-3: Accurate audit trail
Each check records what was compared (the actual values or a description), so a person reviewing the decision can see exactly what the code checked. Never record only "passed" or "failed" without saying what was compared.

**How enforced:** Each check dict includes a `"checked"` string with the values or a description: e.g., "₹2501 against limit ₹2500 for grade 3", "expense date 2026-11-08 is 31 days old", "vendor 'Cafe Aroma' and date '2026-12-07' already claimed".

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module4.py`**: 11 locked tests covering all three rules, edge cases (exactly at limit, exactly 30 days, duplicate vendor normalization), and the decision logic (approved vs refused vs manager review, which rule wins). All must pass.

2. **Full test suite with `uv run pytest`**: All earlier modules' tests still pass, confirming we didn't break existing code.

3. **End-to-end test through the CLI**: `uv run ask.py --receipt receipts/RC-14.png --as E012` reads the receipt, then `uv run ask.py "Yes, file it" --as E012` files it. The result must be "Approved automatically (AUTO-001)", confirming the whole flow works.

4. **Code quality with `uv run check.py`**: Linting and formatting rules pass.
