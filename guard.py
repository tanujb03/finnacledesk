"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern: E or e, followed by 3 or 4 digits, as a whole word
STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3,4}\b')


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    # Check each found ID against the asker's ID (case-insensitive)
    for found_id in found_ids:
        if found_id.upper() != asker_id.upper():
            # Found an ID that isn't the asker's own
            return {
                "title": "Access denied",
                "reason": f"You can only view your own information. Questions about other employees' data are not allowed."
            }
    
    # No other employee IDs found, or only the asker's own ID
    return None
