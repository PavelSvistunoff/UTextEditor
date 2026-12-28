# Complexity review — 2026-12-28

Scope: all Python source files under `app/`, initially 119 files and 24,892 physical lines at `9f4918f`. This is a behavior-preserving readability review and a repository-wide static complexity inventory, not a new security or native-device acceptance audit.

## Measurement
Measured using Ruff 0.17.8, with no repository rule exclusions:

```sh
uvx ruff@0.17.8 check app --select C901 --config 'lint.mccabe.max-complexity=10'
```

| Stage | Functions over complexity 10 | Maximum complexity |
| --- | ---: | ---: |
| Baseline | 79 | 44 |
| Domain pass | 54 | 44 |
| UI workflow pass | 35 | 26 |
| Inline retrieval, project persistence and author workflows | 19 | 18 |
| Remaining MainWindow workflows | 0 | 10 |

Complexity is a signal, not a substitute for correctness. No application functions exceed 10 after the final pass. No dependency, application requirement, formatter configuration or CI gate was loosened. The new CI check enforces the measured threshold, duplicate-definition and undefined-name checks; Ruff is an isolated pinned tool, not an application dependency.

## Changes
- Separate input validation, capture, prompt composition, model calls and response checks in AI and project workflows.
- Consolidate grouped and ungrouped scene capture without changing manuscript ordering; preserve the snapshot, stale-source and cancellation checks.
- Separate semantic retrieval ranking, selection, source policy and budget checks.
- Separate transaction validation, captured file bytes, staging/rollback, recovery inspection, revision and writing goal validation.
- Give individual reviewed UI workflows a per-request coordinator for captured state, consent, queued worker callbacks, generation checks and cleanup; split menu construction, tree rendering and revision details.
- Keep the provider-dispatch policy matrix aligned with moved call sites. Add regression coverage for grouped/ungrouped Auto-writer scenes.

## Verification
- First pass: full Linux Qt offscreen suite, 1,897 passed, 14 skipped, 5 live tests deselected.
- Second pass: focused tests for structured setup, scene drafting, RAG generation/completion, planning, character development, settings and project/document workflows. One asynchronous continuity test timed out in an overlapping local run and passed on isolated rerun and on the repeated module suite.
- F821 (undefined names) checks passed; Qt translation source extraction and catalog validation passed.
- Second-pass combined platform verification: [GitHub Actions 52338312728](https://github.com/PavelSvistunoff/UTextEditor/actions/runs/52338312728), Linux/macOS/Windows all successful (Linux: 1,897 offline tests passed).
- Third pass: automatic retrieval context (cache identity, byte verification, deadline fallback, serialized worker and displayed-ghost validation), project/index persistence and rollback, Auto-writer and full translation confirmation/capture/commit, character profile request lifecycle. All app modules outside the MainWindow are now at or below C901 10. Targeted automatic retrieval, project/rollback, translation/Auto-writer and character/analysis regression modules and translation source extraction were exercised. [Third-pass CI 52342153164](https://github.com/PavelSvistunoff/UTextEditor/actions/runs/52342153164) passed on all three platforms: Linux 1,897 offline + 11 X11 tests and installed wheel smoke; macOS 1,897 offline; Windows 1,868 offline. The five live tests were not run. No real Ollama model, native macOS/Windows user session or manuscript was used.

## Final MainWindow pass
- Separate character profile timeline preparation, verified scene associations and relationship selection from UI mutation; keep author confirmation, stable IDs and manifest verification.
- Separate text-entry removal and link choices, save-before-removal, export selections and unsaved buffer capture.
- Separate recovery modes, selection and restore; preserve explicit destructive-action confirmation and asynchronous disk reads.
- Separate external-change review from disk re-verification and editor staging; preserve dirty edits, buffer revision and digest checks and the explicit save requirement.
- Separate save destination validation and binding refresh, search buffer budget and work completion, analysis disclosure and dispatch, generated-text staleness checks, AI consent persistence and completion input/review stages.
- Move the existing completion provider dispatch policy inventory to its new owning method, without changing the policy/test references.

## Final static quality gate

Application scope: all 119 tracked Python source files under `app/` (confirmed by Ruff’s file inventory). Run:

```sh
uvx ruff@0.17.8 check app --select C901,F811,F821 --ignore-noqa --config 'lint.mccabe.max-complexity=10'
```

Result: **all checks passed**; 0 C901 violations, maximum 10 (37 functions at exactly 10 when checked with threshold 9). This does not assert there are no bugs, nor that cyclomatic complexity fully captures readability. The gate uses [Ruff's McCabe complexity configuration](https://docs.astral.sh/ruff/settings/#lint_mccabe_max-complexity) and [uv's isolated tool runner](https://docs.astral.sh/uv/concepts/tools/). No rule suppression, new application dependency or test removal.

Fourth-pass focused suite: **476 passed, 1 skipped** (Linux Qt offscreen), covering editor/project UI, recovery, search, analysis, reviewed completion and provider dispatch policy; localization extraction and catalog validation passed. The final full platform verification is recorded by its own GitHub Actions run.

## Residual maintainability notes

A separate statement-count scan (`PLR0915`, threshold 50) flags six functions: settings validation, four UI constructors, and MainWindow menu/action construction. Their maximum cyclomatic complexity is within the agreed threshold. Large declarative widget initialization does not by itself imply excessive branching; splitting it mechanically would obscure initialization order. MainWindow remains the central orchestration module. Future architectural changes should be driven by actual responsibilities and tests, not by a line-count target. Live model behavior and interactive native-platform acceptance remain separate from CI.
