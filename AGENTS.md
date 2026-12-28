# UTextEditor — Codex Instructions

## Documentation entry points and authority

1. [TASKS.md](TASKS.md) is the executable **unfinished** backlog; select exact subtask IDs and gates, not a historical parent title.
2. [IMPLEMENTATION_PROGRESS.md](IMPLEMENTATION_PROGRESS.md) is the latest resume pointer; historical checkpoints and dated [docs/](docs/) verification notes are evidence, not active instructions.
3. [README.md](README.md) describes shipped behavior; [SPEC.md](SPEC.md) is the detailed contract; [README.uk.md](README.uk.md) is a Ukrainian user overview.
4. [UNIMPLEMENTED_FEATURES.md](UNIMPLEMENTED_FEATURES.md) is an inventory of risks/proposals **not** automatically approved for implementation.
5. Inspect the checked-out code and tests before assuming an open ticket means absent code. Older attached Markdown snapshots may predate the repository.

**Fast start:** `git status --short` → selected IDs → latest checkpoint → owning code/tests → bounded batch → focused/full tests → short checkpoint.

## Project

UTextEditor is a desktop text editor inspired by GEdit.

The complete product specification is documented in `README.md`.

Before implementing a feature, read `README.md` and follow its requirements.

`README.md` is the concise source of truth for current behavior and product
scope. `SPEC.md` contains detailed acceptance requirements, some of which
describe earlier or future scope; check the current status in `README.md` and
`UNIMPLEMENTED_FEATURES.md` before treating a specification section as an
implemented feature. Preserve explicit user control over manuscript changes.

## Repository map

| Location | Responsibility |
| --- | --- |
| `app/main.py` | Startup, logging, and application construction |
| `app/ui/` | Qt widgets, dialogs, window orchestration, and background workers |
| `app/document/` | Text/document state, encodings, file operations, recovery, revisions, and export |
| `app/project/` | Project model, validation, filesystem operations, and project workflows |
| `app/project/character_context.py` | Bounded, scene-scoped character context for local AI workflows |
| `app/ai/` | `AIProvider`, prompt construction, response validation, and Ollama HTTP client |
| `app/settings/` | User settings persistence and defaults |
| `tests/` | Offline unit and UI tests using fake providers and mocked I/O |

Start tracing a behavior from its owning service/model, then follow the UI
caller and its tests. `app/ui/main_window.py` coordinates many workflows; keep
domain rules and persistence logic in their owning packages rather than adding
more business logic there.

Structured character profiles, directed relationships, and optional scene
associations are part of the version-1 YAML manifest. Scene-focused AI requests
must use `character_context.py` and include only explicitly associated
profiles for completion, analysis and scene-development requests. Whole-project
Auto-writer additionally includes all textual profiles and relationships as
background, while explicit associations still determine scene presence. Character
profile generation includes all project reference notes. Neither workflow may
silently truncate this reference material. Planning may use the compact
project-level motivation summary.

## Logical task batches and continuation

- Prefer one high-risk ticket, or **1–4 related subtasks of one parent**, in a bounded batch. Whole-backlog authorization permits **sequential checked batches** and never justifies skipped gates.
- Write criterion-by-criterion preconditions, failure and stale-state tests for each selected ticket. Investigate existing implementation first and preserve unrelated worktree changes.
- Run focused tests, then the full offscreen suite where practical. Only direct native tests can close native .V2 gates; without the platform report `BLOCKED`, not `COMPLETE`.
- Report per-subtask `COMPLETE`, `CHECKPOINT` or `BLOCKED` and the separate parent status. Complete parents only when every acceptance criterion is met.
- If work remains, prepend a 10–20-line checkpoint: selected IDs, outcomes, criteria, changed files/branch, test commands/results, skipped/native checks, blockers and exact resume command.
- Do not jump to unrelated parent tasks, truncate Qt undo to meet memory goals, or claim arbitrary-writer save safety.

## Change workflow

1. Read the relevant README requirements and the owning implementation/tests.
2. Search for an existing helper or workflow before adding another abstraction.
3. Keep changes scoped; preserve unrelated worktree changes and do not edit generated files.
4. For behavior changes, add a focused regression test and update README behavior
   or architecture notes when user-visible behavior changes.
5. Run the narrow test module first, then `python -m pytest` for a complete
   change. Run the pinned complexity/name check used by CI:
   `uvx ruff@0.17.8 check app --select C901,F811,F821 --ignore-noqa --config 'lint.mccabe.max-complexity=10'`.
   Do not bypass the gate or split methods solely to reduce the metric. No
   formatter is configured.
6. Review `git diff --check` and the final diff before finishing.

Useful test targets:

| Area | Tests |
| --- | --- |
| Ollama requests and provider behavior | `tests/test_ollama_client.py` |
| AI prompt/context/validation | `tests/test_prompts.py`, `tests/test_completion_service.py`, `tests/test_spellcheck_service.py` |
| Editor and Qt window behavior | `tests/test_editor_widget.py`, `tests/test_project_ui.py` |
| Projects and AI-assisted project workflows | `tests/test_project_domain.py`, `tests/test_project_setup.py` |
| Files, recovery, revisions, and export | `tests/test_document.py`, `tests/test_recovery.py`, `tests/test_revisions.py`, `tests/test_export.py` |
| Settings and startup | `tests/test_settings.py`, `tests/test_main.py` |

Qt tests run headlessly with `QT_QPA_PLATFORM=offscreen`. Tests must not need
a running Ollama server; mock network calls or use a fake `AIProvider`.

## Production verification

- Use the committed resolution (`uv sync --locked --extra test`) for a
  reproducible test run; do not silently raise published OS or Python
  compatibility minimums to match a newer locked Qt wheel.
- Keep offscreen tests, Linux X11 checks, and a wheel installed outside the
  checkout distinct. Hosted macOS/Windows offscreen tests do not substitute
  for interactive platform checks. Never send real manuscripts to validate CI.
- Preserve the user's approval and destination disclosure before AI-assisted
  writes or optional context sharing. Bound responses and report deadline
  limits honestly: cooperative cancellation is not a guarantee that an
  in-flight system call ends immediately.
- For improved save, export or recovery behavior, test interruption and stale
  state, not just a successful write. Do not equate same-directory replacement
  or a pre-commit digest check with exclusion of unrelated processes.

## Technology

Use:

* Python 3.12+
* PySide6 / Qt 6
* Ollama
* `gemma4:12b`
* pytest
* pyproject.toml

The application must remain a native desktop application.

## Architecture

Keep UI, document management, and AI integration separated.

AI integration must use an abstraction layer:

```python
AIProvider
```

Ollama implementation should be isolated in:

```text
app/ai/ollama_client.py
```

Do not call Ollama directly from GUI widgets.

## Important implementation boundaries

- Provider methods are synchronous by design; invoke them only through the
  existing worker pattern (`FunctionWorker`/`QThreadPool`) from UI workflows.
  Return UI updates through queued Qt signals.
- Any asynchronous result that can affect an editor or project must be checked
  against its captured document/project/settings generation before applying.
- AI output is untrusted. Validate it at the service boundary, and never
  silently apply generated or corrected text. Bulk project updates must retain
  their snapshot, conflict checks, and transactional rollback behavior.
- `generate_private` means internal workflow generation, not private logging:
  Ollama requests and responses are visible in the in-memory AI debug window.
  Treat those diagnostics as potentially containing manuscript text.
- Keep Ollama HTTP payloads, endpoint handling, and raw response parsing inside
  `app/ai/ollama_client.py`; UI and project services use `AIProvider`.

## AI

Default provider:

```text
Ollama
http://localhost:11434
```

Default model:

```text
gemma4:12b
```

AI requests must never block the GUI thread.

Completion requests must support cancellation or stale-response detection.

Never insert an AI completion directly into the document without explicit user acceptance.

`Tab` accepts an inline completion.

`Esc` rejects an inline completion.

## Clean Code discipline for Codex

Apply the project-specific [Clean Code guidelines](docs/clean-code-codex.md)
to **new and directly modified code**. They adapt the principles of Robert C.
Martin's *Clean Code* to Python and PySide6; they are not a request for a
repository-wide rewrite. In every selected task:

1. Prefer clear, intention-revealing names and consistent terminology.
2. Keep functions focused, with evident side effects, guard clauses and
   minimal meaningful arguments; do not impose arbitrary length limits.
3. Keep domain rules in the owning service/model, Qt UI as orchestration and
   the Ollama protocol inside its provider boundary.
4. Deduplicate actual business rules without speculative interfaces or
   unnecessary dependencies. Choose readable, simple control flow.
5. Handle exceptional, cancelled and stale states explicitly; preserve
   diagnostics, dirty manuscript data, undo and transactional behavior.
6. Explain **why** in comments where needed; replace stale comments and
   commented-out code with accurate code or documentation.
7. Add readable deterministic tests for behavior and failure paths. Refactor
   incrementally and only within the selected ticket's scope.

**Priority order:** correctness and user-data safety → task acceptance gates →
readability and maintainability → style. Do not turn these guidelines into
unrelated refactoring tasks or claim that offscreen tests establish native
accessibility. Include the [completion review checklist](docs/clean-code-codex.md#codex-completion-review-apply-to-each-selected-ticket)
in the final review of code changes.

## Code Quality

Prefer simple, maintainable code over unnecessary abstraction.

Do not introduce dependencies unless they provide clear value.

Keep functions and classes reasonably small.

Use type hints.

Handle errors explicitly.

Do not silently swallow exceptions.

## Testing

Add or update tests when changing behavior.

Run:

```bash
pytest
```

after making changes.

Do not require a running Ollama instance for unit tests.

Use mocks for Ollama in tests.

## GUI

The GUI must remain responsive during:

* Ollama requests
* file operations
* spell checking
* completion generation

Do not perform blocking network or AI operations on the Qt GUI thread.

## Documentation

Update `README.md` when project behavior or architecture changes.

Do not put implementation details into `README.md` unless they are useful to developers or users.

## Git

Do not modify unrelated files.

Do not rewrite existing history.

Do not commit secrets, API keys, credentials, or local configuration.

Before considering a task complete:

1. Run relevant tests.
2. Check the resulting diff.
3. Verify that the implementation matches `README.md`.
