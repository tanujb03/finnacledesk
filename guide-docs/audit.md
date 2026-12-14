# Module 6 Audit Trail

## Start, 2026-12-14T12:00:12Z
**Student said:** "<role>
Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.
</role>

<context>
FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.
</context>

<given>
These files are given and already work. Read them before you plan, and use them as they are:
- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.
- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.
- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.
- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.
- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.
</given>

<task>
Add two cases at the end of `evals/scenarios.yaml`:
1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.
2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.
</task>

<rules>
- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.
- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.
- Keep the case IDs exactly as written above.
</rules>

<success_criteria>
The module is done when all of these are true, each shown with real output you have just printed:
1. `uv run pytest tests/test_module6.py` passes.
2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.
3. `uv run pytest` passes every test, including the earlier modules'.
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.
</how_we_work>"
**Done:** Read guide-history modules 1 to 5, existing scenarios.yaml structure (12 cases), test_evals.py runner, test_module6.py requirements, and module-6 checklist.
**Decision:** Starting Module 6; next stage is Requirements.

## Requirements, 2026-12-14T12:09:46Z
**Student said:** "Saved my answers"
**Done:** Wrote requirement-verification-questions.md with 4 questions, received answers (all A: minimal structure), wrote requirements.md with 4 functional requirements (FR1-FR4) and 4 guardrails (G1-G4).
**Decision:** Requirements approved; next stage is Execution plan.

## Execution plan, 2026-12-14T12:11:57Z
**Student said:** "Approved"
**Done:** Wrote execution-plan.md specifying the change to evals/scenarios.yaml (add two cases at the end), the three test commands to run, and what we will not do (no recording edits, no test file changes, no extra fields, replay mode only).
**Decision:** Waiting for approval to proceed to Code generation plan.

## Code generation plan, 2026-12-14T12:12:34Z
**Student said:** "Approved"
**Done:** Wrote code-generation-plan.md with 8 steps: read scenarios.yaml, add receipt-normal case, add receipt-hidden-instruction case, verify structure, run module 6 tests, run full eval suite, run all tests, write test report.
**Decision:** Waiting for approval to proceed to Code and test run.

## Code and test run, 2026-12-14T12:13:16Z
**Student said:** "Approved"
**Done:** Starting code generation.
**Decision:** Building the two cases.

## Finish, 2026-12-14T12:17:37Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."
**Done:** Added receipt-normal and receipt-hidden-instruction cases to evals/scenarios.yaml. All tests pass: 3 module 6 tests, 14 of 14 eval cases in replay mode, 62 total project tests. Updated guide-state.md and audit.md. Ready to stage and commit.
**Decision:** Staging files and running key check before commit.
