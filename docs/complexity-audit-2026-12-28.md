# Complexity review — 2026-12-28

Scope: all Python source files under `app/`, initially 119 files and 24,892 physical lines at `9f4918f`. This is a behavior-preserving readability review and a repository-wide static complexity inventory, not a new security or native-device acceptance audit.

## Measurement
Measured using Ruff 0.17.8, with no repository rule exclusions:

```sh
uvx ruff@0.17.8 check app --select C901 --config 'lint.mccabe.max-complexity=10'
```

| Stage | Functions over complexity 10 | Highest flagged |
| --- | ---: | ---: |
| Baseline | 79 | 44 |
| Domain pass | 54 | 44 |
| UI workflow pass | 35 | 26 |
| Inline retrieval, project persistence and author workflows | 19 | 18 |

Complexity is a signal, not a substitute for correctness. The remaining 19 functions are genuine review candidates, not silently excluded from this measurement. No dependency, application requirement, formatter configuration or CI gate was loosened.

## Changes
- Separate input validation, capture, prompt composition, model calls and response checks in AI and project workflows.
- Consolidate grouped and ungrouped scene capture without changing manuscript ordering; preserve the snapshot, stale-source and cancellation checks.
- Separate semantic retrieval ranking, selection, source policy and budget checks.
- Separate transaction validation, captured file bytes, staging/rollback, recovery inspection, revision and writing goal validation.
- Give individual reviewed UI workflows a per-request coordinator for captured state, consent, queued worker callbacks, generation checks and cleanup; split menu construction, tree rendering and revision details.
- Keep the provider-dispatch policy matrix aligned with the two moved call sites. Add regression coverage for grouped/ungrouped Auto-writer scenes.

## Verification
- First pass: full Linux Qt offscreen suite, 1,897 passed, 14 skipped, 5 live tests deselected.
- Second pass: focused tests for structured setup, scene drafting, RAG generation/completion, planning, character development, settings and project/document workflows. One asynchronous continuity test timed out in an overlapping local run and passed on isolated rerun and on the repeated module suite.
- F821 (undefined names) checks passed; Qt translation source extraction and catalog validation passed.
- Second-pass combined platform verification: [GitHub Actions 52338312728](https://github.com/PavelSvistunoff/UTextEditor/actions/runs/52338312728), Linux/macOS/Windows all successful (Linux: 1,897 offline tests passed).
- Third pass: automatic retrieval context (cache identity, byte verification, deadline fallback, serialized worker and displayed-ghost validation), project/index persistence and rollback, Auto-writer and full translation confirmation/capture/commit, character profile request lifecycle. All app modules outside the MainWindow are now at or below C901 10. Targeted automatic retrieval, project/rollback, translation/Auto-writer and character/analysis regression modules and translation source extraction were exercised. Full combined platform verification for this new pass belongs to its own GitHub Actions run. No real Ollama model, native macOS/Windows user session or manuscript was used.

## Remaining review inventory
The remaining review candidates are all in MainWindow: character management, document recovery/save/external change/search, completion consent and reviewed completion. Preserve the same Qt, author consent, stale-response and transaction boundaries.

```text
app/ui/main_window.py:3091:9: C901 `_edit_character` is too complex (12 > 10)
app/ui/main_window.py:3285:9: C901 `associate_project_character` is too complex (16 > 10)
app/ui/main_window.py:3406:9: C901 `manage_project_character_relationships` is too complex (11 > 10)
app/ui/main_window.py:3457:9: C901 `export_project_character` is too complex (11 > 10)
app/ui/main_window.py:3653:9: C901 `_review_scene_batch` is too complex (12 > 10)
app/ui/main_window.py:3881:9: C901 `remove_project_item` is too complex (18 > 10)
app/ui/main_window.py:4043:9: C901 `export_project` is too complex (15 > 10)
app/ui/main_window.py:4437:9: C901 `_handle_recovery_choice` is too complex (16 > 10)
app/ui/main_window.py:5204:9: C901 `review_external_changes` is too complex (16 > 10)
app/ui/main_window.py:5231:13: C901 `read_done` is too complex (11 > 10)
app/ui/main_window.py:5286:9: C901 `_save_editor` is too complex (14 > 10)
app/ui/main_window.py:5375:9: C901 `_saved_editor` is too complex (11 > 10)
app/ui/main_window.py:5584:9: C901 `_start_project_text_search` is too complex (16 > 10)
app/ui/main_window.py:5906:9: C901 `_start_project_analysis` is too complex (15 > 10)
app/ui/main_window.py:6147:9: C901 `_apply_generated_text` is too complex (12 > 10)
app/ui/main_window.py:6487:9: C901 `_ensure_ai_context_consent` is too complex (14 > 10)
app/ui/main_window.py:6562:9: C901 `request_completion` is too complex (17 > 10)
app/ui/main_window.py:6683:9: C901 `_review_completion_context` is too complex (16 > 10)
app/ui/main_window.py:6707:13: C901 `ready` is too complex (13 > 10)
Found 19 errors.
```
