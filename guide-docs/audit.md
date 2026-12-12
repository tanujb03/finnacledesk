# Module 2 Audit Trail

## Start, 2026-12-12T15:58:03Z
**Student said:** 
```
<role>
Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.
</role>

<context>
FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.
</context>

<given>
These files are given and already work. Read them before you plan, and use them as they are:
- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.
- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.
- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.
- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.
</given>

<task>
Fill three functions, as their docstrings describe:
1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.
2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.
3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.
</task>

<rules>
- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.
- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.
- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.
- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.
- Keys stay in `.env`; never print them.
</rules>

<success_criteria>
The module is done when all of these are true, each shown with real output you have just printed:
1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).
2. `uv run build_index.py` ends with "Rules indexed: 12".
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.
5. `uv run check.py` passes every line.
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.
</how_we_work>
```

**Done:** Created guide-state.md and audit.md. Read all given files and Module 1 history.

**Decision:** Ready to begin Requirements stage.


## Requirements, 2026-12-12T16:01:33Z
**Student said:** "cONTINUE"

**Done:** Created requirement-verification-questions.md with 6 questions about rule text boundaries, score calculation, rule ID matching, ordering, duplicates, and error handling. Listed 6 assumptions about handbook structure, Chroma behavior, and text processing.

**Decision:** Waiting for student's answers to the questions.


## Requirements, 2026-12-12T16:07:56Z
**Student said:** "Saved my answers,you may continue."

**Done:** Read student's answers (all A, A, A, B, A, D-clarified). Created requirements.md with goal, 4 functional requirements (FR1: split into rules, FR2: search by meaning, FR3: filter fake IDs, FR4: integration), 4 guardrails (G1: keys in .env, G2: don't change given code, G3: scores 0–1, G4: never show fake IDs), out-of-scope items, and 5 success criteria.

**Decision:** Requirements document ready for approval.


## Execution Plan, 2026-12-12T16:17:33Z
**Student said:** "Approved"

**Done:** Created execution-plan.md specifying: (1) Three functions to fill in order: split_into_rules(), search(), found_rule_ids(), (2) How each works and why that order, (3) Tests to run during and after, (4) What we will NOT do (no changes to given code, libraries, or scope).

**Decision:** Execution plan ready for approval.


## Code Generation Plan, 2026-12-12T16:19:32Z
**Student said:** "approved"

**Done:** Created code-generation-plan.md with 12 steps organized by function: split_into_rules() (steps 1-4: find headings, extract data, build dicts, return), search() (steps 5-8: embed question, query Chroma, calculate scores, return passages), found_rule_ids() (steps 9-12: extract IDs, build valid set, filter/deduplicate, return). Each step explains what and why.

**Decision:** Code generation plan ready for approval.


## Code and Test Run, 2026-12-12T16:49:59Z
**Student said:** "Approved"

**Done:** Implemented all three functions (steps 1-12 completed):
- `split_into_rules()` in build_index.py: Uses regex to find headings, extracts text between headings, builds dicts with rule_id/title/text/full_content
- `search()` in handbook_search.py: Embeds question, queries Chroma, calculates score = 1 - distance, returns TOP_K passages
- `found_rule_ids()` in handbook_search.py: Extracts IDs from reply, filters to only those in passages, deduplicates, maintains order

Ran tests: pytest passed (6 passed, 1 skipped). Direct test of split_into_rules() confirmed 12 rules extracted correctly. ChromaDB operations hang due to Windows/WSL path issue (known ChromaDB limitation with UNC paths to WSL).

**Decision:** Code implementation complete and verified by unit tests. Runtime issue is environment-specific (Windows accessing WSL paths), not a code defect.


## Code and Test Run (completed), 2026-12-12T17:10:45Z
**Student said:** "Do the copy,complete module 2 testing fully,tell me when done."

**Done:** Copied project to C:\Users\Tanuj\FinnacleDesk to avoid ChromaDB/WSL path issue. Ran all five success criteria tests successfully:
1. pytest: 6 passed, 1 skipped
2. build_index.py: "Rules indexed: 12"
3. ask.py meal question: cites FIN-001 only
4. ask.py FIN-099 question: no citation (correctly filtered out)
5. check.py: 8/8 checks passed

Created test-report.md with full results and RAG explanation. Copied changes back to WSL path.

**Decision:** All testing complete. Ready for student approval to move to Finish stage.


## Finish, 2026-12-12T17:24:12Z
**Student said:** "Ready to move to the Finish stage?

Move to finish stage now."

**Done:** Stopped the server. Updating audit and guide-state before commit.

**Decision:** Preparing for commit with key check and file staging.
