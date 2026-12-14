# Requirement Verification Questions - Module 4

## Question 1: Duplicate check timing
When checking for duplicates (FIN-008), should we include the current claim being filed in the duplicate check, or only the claims already on file?

**Options:**
- A. Only check against `earlier_claims` (what's already filed) *(Recommended)*
- B. Also check if the claim would duplicate itself
- C. Other (please describe)

**Reasoning:** The function signature calls it `earlier_claims`, and the tests show claims already on file. The current claim isn't filing twice.

[Answer]:A

---

## Question 2: Vendor normalization details
For duplicate detection, vendors match "ignoring capitals and extra spaces". Should we also handle punctuation differences (e.g., "Cafe-Aroma" vs "Cafe Aroma")?

**Options:**
- A. Only lowercase and trim/collapse spaces as stated *(Recommended)*
- B. Also remove punctuation
- C. Also handle common abbreviations (St. vs Street)
- D. Other (please describe)

**Reasoning:** The docstring and test say "capitals and extra spaces". The test shows `"Cafe  Aroma "` matching `"CAFE AROMA"`. Adding more would go beyond the stated requirement.

[Answer]:A

---

## Question 3: Date comparison for the deadline
For FIN-003, "30 days passes, 31 fails". Is this calendar days from the expense_date to today, inclusive or exclusive of today?

**Options:**
- A. Inclusive: (today - expense_date).days <= 30 *(Recommended)*
- B. Exclusive: (today - expense_date).days < 30
- C. Other (please describe)

**Reasoning:** The test `test_thirty_days_old_passes` has expense_date `2026-11-09` and today `2026-12-09`, which is exactly 30 days. It passes. So 30 is the limit, inclusive.

[Answer]:A

---

## Question 4: Multiple rule failures
If a claim fails more than one rule (e.g., both duplicate and over deadline), which `decided_by` do we return?

**Options:**
- A. The first rule that fails in order (FIN-001, then FIN-003, then FIN-008) *(Recommended)*
- B. FIN-008 (duplicate) always wins if it fails
- C. Other (please describe)

**Reasoning:** The test `test_a_duplicate_wins_over_the_deadline` shows a claim that is both duplicate and 38 days old returns `decided_by == "FIN-008"`. The docstring says "in this order" but the test shows duplicate wins. I'll follow the test.

[Answer]:B

---

## Question 5: Grade not in the rules
If the employee's grade is not empty but also not in the meal_limit dictionary (e.g., grade "4" when rules only have "1", "2", "3"), what should happen?

**Options:**
- A. Manager review with decided_by "" *(Recommended)*
- B. Treat it the same as empty grade
- C. Refuse the claim
- D. Other (please describe)

**Reasoning:** The docstring says "no limit known for the grade" goes to manager_review. An unknown grade has no limit.

[Answer]:A

---

## Assumptions

1. **Date format:** The `expense_date` in the claim dict is a string in ISO format (YYYY-MM-DD), and `today` is a `datetime.date` object. We'll parse the string to compare as dates.

2. **Amount type:** The `amount` in the claim is a number (int or float), already parsed from any currency formatting.

3. **Vendor field:** The `vendor` string in both the claim and earlier_claims is a plain string, possibly with leading/trailing spaces and multiple internal spaces.

4. **Check ordering:** The three checks appear in the result's `checks` list in the order FIN-001, FIN-003, FIN-008, even if an earlier one fails (we evaluate all three and report all results).

5. **Empty grade:** If `grade` is an empty string `""`, there's no known limit, so the claim goes to manager review.
