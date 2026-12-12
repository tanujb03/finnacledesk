# Requirements Verification Questions - Module 1

## Question 1: Error handling scope
When a Gemini API call fails (network issue, overload, timeout), what errors should trigger a retry versus immediately raising GeminiAPIError?

**Options:**
A. Retry all exceptions (RuntimeError, network errors, timeouts, etc.)
B. Retry only specific network/transient errors (503, timeouts) and fail immediately on auth errors
C. Retry RuntimeError and Exception subclasses only
D. Other (please describe)

**Recommended:** A
**Reasoning:** The tests show RuntimeError("503 The model is overloaded") being retried. For simplicity and reliability in Module 1, retrying all exceptions during the API call gives the best user experience. Auth errors would occur on first attempt anyway.

[Answer]:A

---

## Question 2: Response text handling
If Gemini returns a response with no text content (empty or missing), what should `call_gemini()` return?

**Options:**
A. Return empty string "" for reply field
B. Raise GeminiAPIError("No response text")
C. Return a default message like "I couldn't generate a response"
D. Other (please describe)

**Recommended:** A
**Reasoning:** The docstring says `reply: the answer's text ("" if there is none)`. Returning empty string is explicit and lets the caller (handler.py) decide how to present it.

[Answer]:A

---

## Question 3: Duration measurement
Should the duration field measure only the successful call, or the total time including all retry attempts?

**Options:**
A. Total time including all retry attempts and waits
B. Only the final successful call duration
C. Sum of all attempt durations (excluding wait times)
D. Other (please describe)

**Recommended:** A
**Reasoning:** From a service desk perspective, the employee waits for the total time. This gives a realistic picture of the actual latency they experience. The docstring says "the seconds the call took, including any retries."

[Answer]:A

---

## Question 4: Logging during retries
Should the function log retry attempts (warnings/info about failures and retries)?

**Options:**
A. Yes, log each retry attempt with warning level
B. Yes, log only after final failure
C. No, let tenacity handle logging through its own mechanism
D. Other (please describe)

**Recommended:** C
**Reasoning:** The module already has logging configured. Tenacity can handle retry logging if needed. For Module 1, keeping it simple avoids log noise. The handler already logs the final result.

[Answer]:C

---

## Question 5: Token count validation
Should the function validate that usage_metadata contains positive token counts, or trust the response?

**Options:**
A. Trust the response and pass through whatever Gemini returns
B. Validate that all counts are >= 0, raise error if invalid
C. Validate and default to 0 if missing
D. Other (please describe)

**Recommended:** A
**Reasoning:** The tests expect exact values from Gemini. If Google's API returns unexpected data, that's a bigger problem. Trusting the response keeps the code simple and matches the test expectations.

[Answer]:A

---

## Question 6: Client creation
Should the genai.Client be created once per call_gemini() invocation, or could it be reused across calls?

**Options:**
A. Create new client on every call_gemini() invocation
B. Create a module-level client once and reuse it
C. Use a singleton pattern or caching
D. Other (please describe)

**Recommended:** A
**Reasoning:** The tests mock genai.Client per call. Creating it fresh each time is simple, matches the test structure, and avoids state issues. Performance impact is minimal for Module 1's scope.

[Answer]:A

---

## Assumptions

1. **API key is always present**: We assume `os.getenv("GEMINI_API_KEY")` returns a valid key because check.py validates this before the desk runs.

2. **Network availability**: We assume basic network connectivity exists. The retry mechanism handles transient failures, not prolonged outages.

3. **Gemini API stability**: We assume the Gemini API structure (usage_metadata fields, response.text) remains stable as documented.

4. **Single-threaded context**: Module 1 handles one message at a time. No concurrent call handling is needed yet.

5. **Test framework is authoritative**: The locked test file defines the exact behavior required. Any ambiguity is resolved by what the tests expect.

---

Please review these questions and provide your answers. If any assumptions are incorrect or if you need clarification on anything, let me know!
