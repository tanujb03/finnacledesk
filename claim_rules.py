"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Helper function to normalize vendor names for duplicate detection
    def normalize_vendor(vendor: str) -> str:
        """Lowercase, strip, and collapse whitespace runs to one space."""
        return re.sub(r'\s+', ' ', vendor.strip().lower())
    
    # Parse and prepare data
    expense_date = date.fromisoformat(claim["expense_date"])
    amount = claim["amount"]
    vendor = claim["vendor"]
    grade = claim["grade"]
    
    # Build duplicate detection set (one pass through earlier_claims)
    earlier_set = {
        (normalize_vendor(c["vendor"]), c["expense_date"])
        for c in earlier_claims
    }
    
    # Check FIN-001: Meal limit for grade
    limit = rules["meal_limit"].get(grade)
    if limit is not None:
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    else:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' has no known limit"
    
    check_fin001 = {
        "rule_id": "FIN-001",
        "name": "Meal expense within limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Check FIN-003: Deadline (max_age_days)
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    fin003_checked = f"expense date {claim['expense_date']} is {age_days} days old (limit {max_age} days)"
    
    check_fin003 = {
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # Check FIN-008: Duplicate (same vendor and date)
    normalized_vendor = normalize_vendor(vendor)
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    fin008_passed = not is_duplicate
    if is_duplicate:
        fin008_checked = f"vendor '{vendor}' and date '{claim['expense_date']}' already claimed"
    else:
        fin008_checked = f"vendor '{vendor}' and date '{claim['expense_date']}' not previously claimed"
    
    check_fin008 = {
        "rule_id": "FIN-008",
        "name": "No duplicate claim",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Determine decision and decided_by
    # Priority: duplicate wins over deadline if both fail
    checks = [check_fin001, check_fin003, check_fin008]
    
    if all(c["passed"] for c in checks):
        decision = "approved"
        decided_by = "AUTO-001"
    elif not fin008_passed:
        # Duplicate always takes priority (even if deadline also failed)
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    else:
        # FIN-001 failed or no known limit
        decision = "manager_review"
        decided_by = ""
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
