# Code Generation Plan: Module 1 - The Gemini Call

## File: `gemini_client.py`

### Step 1: Add the retry decorator
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` above the existing `@traceable` line
- [x] This decorator from tenacity handles retries automatically: 3 attempts max, waiting 1s, 2s, then 4s between attempts

**Why:** Tenacity's retry decorator wraps the function and catches exceptions, automatically retrying with exponential backoff. This keeps our code clean—we don't need try/except logic for retries.

### Step 2: Record start time
- [x] Add `start_time = time.time()` as the first line in the function body
- [x] This captures when the call began, before any API work

**Why:** We need to measure the total duration including all retry attempts and waits, so we start the clock immediately.

### Step 3: Create the Gemini client
- [x] Add `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] This creates a fresh client instance for this call using the API key from the environment

**Why:** The genai library requires a Client object to make API calls. We read the key from the environment (never hardcode it) and create a new client per call to match the test structure.

### Step 4: Call the Gemini API
- [x] Add `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] This sends the question to Gemini with the system instruction

**Why:** This is the actual API call. We pass three things: (1) which model to use, (2) the user's question text, and (3) the system instruction wrapped in a config object. The response object contains the answer and metadata.

### Step 5: Extract the reply text
- [x] Add `reply = response.text if hasattr(response, "text") and response.text else ""`
- [x] This safely gets the text, defaulting to empty string if missing

**Why:** Sometimes responses might not have text (though rare). Using `hasattr` and a conditional ensures we always return a string, never None, matching the requirements.

### Step 6: Extract token counts from usage_metadata
- [x] Add code to read `response.usage_metadata.prompt_token_count`, `response.usage_metadata.candidates_token_count`, and `response.usage_metadata.total_token_count`
- [x] Store them in a dict: `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`

**Why:** These are the actual token counts Gemini charges for. LangSmith reads these from our return value to calculate cost. We must use the exact values from the response—never estimate or default to zero.

### Step 7: Calculate duration
- [x] Add `duration = time.time() - start_time`
- [x] This gives the elapsed time in seconds (as a float)

**Why:** Subtracting start from end gives us the total time including the API call and any retries. This is the real latency the user experiences.

### Step 8: Return the result dictionary
- [x] Return a dict with three keys: `{"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`

**Why:** The handler expects this exact structure. It uses `reply` to show the user, `usage_metadata` to display token counts, and `duration` to show timing.

### Step 9: Handle complete failure after all retries
- [x] Wrap the entire function body (steps 2-8) in a try/except block
- [x] Catch `tenacity.RetryError` (which tenacity raises after all retries fail)
- [x] In the except block, raise `GeminiAPIError("Gemini API failed after 3 attempts")`

**Why:** When all 3 attempts fail, tenacity raises RetryError. We catch this and convert it to our custom GeminiAPIError, which the handler recognizes and turns into a friendly message for the user.

## Verification Steps (after code is written)
- [x] Read the modified file and verify no other changes were made
- [x] Run `uv run pytest tests/test_module1.py -m "not live"` and confirm all 6 tests pass
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` and confirm it prints a reply with token counts > 0
- [x] Run `uv run check.py` and confirm all 7 checks pass

## Notes
- The `@traceable` decorator stays exactly as-is above the function (now it will be below the `@retry` decorator)
- All imports, MODEL_NAME, GeminiAPIError, function signature, and docstring remain unchanged
- Only the function body (currently just `raise NotImplementedError(...)`) is replaced
