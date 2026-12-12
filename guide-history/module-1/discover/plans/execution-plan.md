# Execution Plan: Module 1 - The Gemini Call

## Overview
This module implements one function: `call_gemini()` in `gemini_client.py`. No other files change.

## Files to Change

### 1. `gemini_client.py`
**What changes:** Replace the `NotImplementedError` body of `call_gemini()` with the implementation.

**What stays:** 
- All imports at the top
- `MODEL_NAME` constant
- `GeminiAPIError` class definition
- The `@traceable` decorator line above `call_gemini()`
- The function signature and docstring

**Implementation approach:**
1. Add tenacity's `@retry` decorator above the `@traceable` decorator
2. Record start time with `time.time()`
3. Create a `genai.Client` with the API key from environment
4. Call `client.models.generate_content()` with model, contents, and config
5. Extract `response.text` (default to `""` if missing)
6. Extract token counts from `response.usage_metadata`
7. Calculate duration
8. Return the dict with reply, usage_metadata, and duration
9. If all retries fail, tenacity will raise `RetryError`—catch it and raise `GeminiAPIError`

## Tests to Write
No new test files. The existing `tests/test_module1.py` is locked and contains all required tests:
- `test_it_returns_the_answer` - checks reply field
- `test_it_returns_the_real_token_counts` - validates token count accuracy
- `test_it_sends_the_question_and_the_instruction` - verifies call structure
- `test_it_reports_how_long_the_call_took` - checks duration field
- `test_a_failure_is_retried` - confirms retry on failure
- `test_it_gives_up_after_three_attempts` - confirms 3-attempt limit
- `test_live_gemini_answers` - real API test (skipped by default)

## Tests to Run
1. **Unit tests:** `uv run pytest tests/test_module1.py -m "not live"` (all 6 non-live tests must pass; excludes the live API test)
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` (must return reply with real token counts > 0)
3. **Full validation:** `uv run check.py` (all 7 checks must pass)
4. **API route test:** `POST /api/chat` via TestClient in check.py (already covered in check.py's `check_chat_endpoint`)

**Note:** The `test_live_gemini_answers` test is marked with `@pytest.mark.live` but doesn't check the RUN_LIVE environment variable. We use `-m "not live"` to skip it and avoid calling the real API during development testing.

## What We Will NOT Do
- Modify `handler.py`, `main.py`, `ask.py`, `check.py`, or any files in `ui/`
- Modify `tests/test_module1.py` (locked)
- Create new test files (unless we want extra tests, which is optional)
- Change the `@traceable` decorator or its parameters
- Change library versions in `pyproject.toml`
- Add logging of retry attempts (keeping it simple per requirements)
- Add validation of token counts (trusting Gemini's response per requirements)
- Create a module-level client (creating fresh per call per requirements)

## Validation Checklist
Before presenting the completed work:
- [ ] All imports remain unchanged
- [ ] `MODEL_NAME` and `GeminiAPIError` unchanged
- [ ] `@traceable` decorator line unchanged
- [ ] Function signature and docstring unchanged
- [ ] Only the function body is new code
- [ ] `uv run pytest tests/test_module1.py -m "not live"` shows all passed (6/6 tests)
- [ ] `uv run ask.py` shows real reply with token counts > 0
- [ ] `uv run check.py` shows all PASS
- [ ] No API keys in any file (will check with git grep on staged files)
