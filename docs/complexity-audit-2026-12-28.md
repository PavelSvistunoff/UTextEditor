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

Complexity is a signal, not a substitute for correctness. The remaining 35 functions are genuine review candidates, not silently excluded from this measurement. No dependency, application requirement, formatter configuration or CI gate was loosened.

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
- Final combined platform verification belongs to GitHub Actions. No real Ollama model, native macOS/Windows user session or manuscript was used.

## Remaining review inventory
The next batches should prioritize inline retrieval / Auto-writer / translation orchestration in `main_window.py`, then project persistence, source capture and remaining document UI methods. Keep tests and source-generation policy checks intact; do not split functions merely to alter the metric.


```text
app/project/auto_writer_context.py:41:9: C901 `prepare` is too complex (11 > 10)
app/project/character_context.py:87:5: C901 `_profile` is too complex (12 > 10)
app/project/inline_context.py:36:9: C901 `capture` is too complex (18 > 10)
app/project/outline.py:67:5: C901 `project_outline_metadata` is too complex (14 > 10)
app/project/rag_index.py:219:9: C901 `_build` is too complex (11 > 10)
app/project/rag_sources.py:278:5: C901 `capture_project_sources` is too complex (14 > 10)
app/project/service.py:108:9: C901 `create` is too complex (12 > 10)
app/project/service.py:246:9: C901 `_add_setup_entries` is too complex (12 > 10)
app/project/service.py:1118:9: C901 `_commit_translation_files` is too complex (13 > 10)
app/project/service.py:1422:9: C901 `_write_text_locked` is too complex (11 > 10)
app/project/service.py:1610:9: C901 `_remove_entry` is too complex (12 > 10)
app/ui/inline_retrieval.py:123:9: C901 `request` is too complex (26 > 10)
app/ui/main_window.py:1321:9: C901 `start_auto_writer` is too complex (22 > 10)
app/ui/main_window.py:1499:9: C901 `_start_project_translation` is too complex (19 > 10)
app/ui/main_window.py:1668:9: C901 `_project_translation_generated` is too complex (15 > 10)
app/ui/main_window.py:3042:9: C901 `_edit_character` is too complex (12 > 10)
app/ui/main_window.py:3216:9: C901 `_suggest_character_profile` is too complex (23 > 10)
app/ui/main_window.py:3337:9: C901 `associate_project_character` is too complex (16 > 10)
app/ui/main_window.py:3458:9: C901 `manage_project_character_relationships` is too complex (11 > 10)
app/ui/main_window.py:3509:9: C901 `export_project_character` is too complex (11 > 10)
app/ui/main_window.py:3705:9: C901 `_review_scene_batch` is too complex (12 > 10)
app/ui/main_window.py:3933:9: C901 `remove_project_item` is too complex (18 > 10)
app/ui/main_window.py:4095:9: C901 `export_project` is too complex (15 > 10)
app/ui/main_window.py:4489:9: C901 `_handle_recovery_choice` is too complex (16 > 10)
app/ui/main_window.py:5256:9: C901 `review_external_changes` is too complex (16 > 10)
app/ui/main_window.py:5283:13: C901 `read_done` is too complex (11 > 10)
app/ui/main_window.py:5338:9: C901 `_save_editor` is too complex (14 > 10)
app/ui/main_window.py:5427:9: C901 `_saved_editor` is too complex (11 > 10)
app/ui/main_window.py:5636:9: C901 `_start_project_text_search` is too complex (16 > 10)
app/ui/main_window.py:5958:9: C901 `_start_project_analysis` is too complex (15 > 10)
app/ui/main_window.py:6199:9: C901 `_apply_generated_text` is too complex (12 > 10)
app/ui/main_window.py:6539:9: C901 `_ensure_ai_context_consent` is too complex (14 > 10)
app/ui/main_window.py:6614:9: C901 `request_completion` is too complex (17 > 10)
app/ui/main_window.py:6735:9: C901 `_review_completion_context` is too complex (16 > 10)
app/ui/main_window.py:6759:13: C901 `ready` is too complex (13 > 10)
Found 35 errors.
```
