"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool takes no arguments."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Takes no input.
    Returns: a JSON list of claims, newest first (by expense_date). Each claim has:
    - claim_id: string (e.g., "EXP-0031")
    - employee_id: string (e.g., "E012")
    - expense_date: string in YYYY-MM-DD format (e.g., "2026-12-02")
    - vendor: string (e.g., "Cafe Aroma")
    - category: string (e.g., "meal")
    - amount: integer in rupees (e.g., 1840)
    - status: string (e.g., "approved", "pending")
    - decided_by: string (approver ID or empty)
    - submitted_on: string in YYYY-MM-DD format (e.g., "2026-12-02")
    """
    # Step 4: Read and validate the asker ID
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker_id in request metadata")
    
    logger.debug("get_my_expense_claims called by %s", asker_id)
    
    # Step 5: Read the CSV file
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Step 6: Filter claims by employee
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Step 7: Sort claims by expense_date descending (newest first)
    sorted_claims = sorted(my_claims, key=lambda c: c["expense_date"], reverse=True)
    
    # Step 8: Convert amount to integer
    for claim in sorted_claims:
        claim["amount"] = int(claim["amount"])
    
    # Step 9: Add debug logging
    logger.debug("Found %d claims for %s: %s", 
                 len(sorted_claims), 
                 asker_id, 
                 [c["claim_id"] for c in sorted_claims])
    
    # Step 10: Return JSON
    return json.dumps(sorted_claims, ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.
