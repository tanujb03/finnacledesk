# Requirements: Module 1 - The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a question to Google's Gemini API and return the answer with accurate token counts for cost tracking. The function must retry transient failures automatically and report how long the call took.

## Functional Requirements

### FR1: Make the API call
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` with:
- Model: `MODEL_NAME` (already defined as `"gemini-3.5-flash-lite"`)
- Contents: `message_text` (the user's question)
- Config: `types.GenerateContentConfig(system_instruction=system_instruction)`

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the call structure.

### FR2: Return the response with accurate token counts
Return a dictionary with three keys:
- `reply`: The text from `response.text`, or empty string `""` if none
- `usage_metadata`: A dict with `input_tokens` (from `prompt_token_count`), `output_tokens` (from `candidates_token_count`), and `total_tokens` (from `total_token_count`)—read directly from the response, never estimated
- `duration`: Seconds the call took (float or int), including all retry attempts and waits

**Test:** `test_it_returns_the_answer` checks reply, `test_it_returns_the_real_token_counts` checks token accuracy, `test_it_reports_how_long_the_call_took` checks duration type.

### FR3: Retry on failure
If the API call raises any exception, retry up to 3 attempts total. Use tenacity's decorators:
- `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`

This waits 1 second after the first failure, then 2 seconds, then 4 seconds.

**Test:** `test_a_failure_is_retried` verifies retries work, `test_it_gives_up_after_three_attempts` verifies it stops after 3.

### FR4: Raise GeminiAPIError after 3 failures
If all 3 attempts fail, raise `GeminiAPIError` with a short message like `"Gemini API failed after 3 attempts"`.

**Test:** `test_it_gives_up_after_three_attempts` expects this exception.

## Guardrails

### G1: Protect the API key
The key must only be read from the environment via `os.getenv("GEMINI_API_KEY")`. Never print, log, or write it to any file.

**Enforcement:** Code reads from env only. The workflow includes a staged-file key check before commit: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

### G2: Keep the tracing decorator
The existing `@traceable` decorator above `call_gemini()` must remain exactly as-is. It sends token counts and cost data to LangSmith.

**Enforcement:** Visual inspection during code review. The decorator line is not modified.

### G3: Measure real duration, not estimated
The `duration` field must come from actual timing (`time.time()` before and after), including all retries and waits—never a constant or estimate.

**Enforcement:** `test_it_reports_how_long_the_call_took` checks the type and that it's >= 0.

### G4: Use real token counts, never invented
Token counts must come directly from `response.usage_metadata`. Never default to 0, never estimate based on text length.

**Enforcement:** `test_it_returns_the_real_token_counts` compares exact values from the fake client's response.

## Out of Scope
- Multi-turn conversation history (Module 3)
- Image handling (Module 2)
- Streaming responses
- Multiple models or model switching
- Custom retry strategies beyond the specified exponential backoff
- Detailed logging of each retry attempt (keep it simple)

## Success Criteria
1. All tests in `tests/test_module1.py` pass (live test skipped): `uv run pytest tests/test_module1.py`
2. CLI command returns a real answer with token counts: `uv run ask.py "What is FinnacleDesk?" --as E012`
3. All checks pass: `uv run check.py`
