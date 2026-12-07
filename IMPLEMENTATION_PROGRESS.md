## CHAR-DEV-01 — verified character development and projection

- COMPLETE: CHAR-DEV-01.V1/V2/V3. All executable tasks in TASKS.md are complete.
- Audit reproduces lossy manual association fields, stale-confirmation reads, duplicate JSON keys and later state in earlier scene prompts.
- Manual edits preserve goals, untouched notes and multiline evidence; staged proposals do not damage unrelated profile values.
- Projection uses the recorded initial baseline and earlier grouped events for scene context; conflicts and ungrouped ambiguity are shown.
- Scene RAG requests retain exact associated IDs and directed links, not the misleading global current arc field; budget and exclusion guards apply.
- Generation discloses language and exact excerpt bounds, verifies saved metadata and scene disk content before and after, and stages reviewed global fields only.
- Selected evidence remains a review artifact; Save does not create narrative events or modify manuscript prose.
- Focused final development suite: 167 passed / 1 skipped; translated manual presence and compatibility tests passed.
- Native Linux Qt/XCB walkthroughs for all four flows: 4 passed in 3.60s. Final focused integrated run: 117 passed / 3 skipped.
- Full Linux offscreen: 1824 passed, 19 skipped. The older dispatch inventory was collected before the two setup calls were registered; the corrected audit and affected workflows passed in the final focused run.
- Updated Ukrainian source parity and compiled catalog; no new dependencies, format migration, real Ollama or macOS claim.
- Review: docs/character-development-audit.md; bounded scope, original state, Undo, explicit Save and stale-result checks retained.
- Verification command: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q tests/test_character_development_audit.py tests/test_analysis_retrieval.py tests/test_rag_context.py
- No open task is queued; UNIMPLEMENTED_FEATURES.md remains a candidate inventory, not an approved backlog.

## AI-SETUP-02 / AI-SCENE-01 — reviewed setup and single-scene drafts

- COMPLETE: AI-SETUP-02.V1/V2/V3, AI-SCENE-01.V1/V2/V3 and RAG-12.V2; AI-SETUP and RAG parents complete.
- Setup generates typed notes and structured profiles, permits reviewed edits/deselection, and adds empty scene files normally.
- Auto-pilot drafts approved scenes and presents a final review. Snapshots and additive atomic application preserve existing files and dirty tabs.
- Dedicated scene actions target the given tree ID or active bound tab; regenerative reference inclusion is explicit.
- Exact source/destination review, language, mandatory target links and chronology apply; non-retrieval path discloses bounded scope.
- Accepted regeneration requires a durable snapshot of the original buffer. One Undo and explicit Save preserve author control.
- Focused post-merge: 119 passed / 2 skipped; additional cancellation/post-snapshot tests: 18 passed / 2 skipped.
- Native Qt Linux/X11: Ukrainian setup saved/reopened; selected scene drafted, regenerated, recovered, undone and explicitly saved.
- Full Linux offscreen: 1818 passed, 18 skipped; the dispatch audit requested records for two new provider calls. Updated the inventory and docs, then re-ran the audit and affected UI tests successfully.
- Ukrainian compiled catalog and extraction parity passed. No live Ollama or native macOS run in this batch.
- Review and evidence: docs/structured-setup.md, docs/scene-drafting.md and docs/rag-scene-links.md. No new dependencies/project format.
- Based on 25c7bdc. Next/final open ticket: CHAR-DEV-01, history and development evidence audit and verification.
- Resume command: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q tests/test_character_development.py tests/test_analysis_retrieval.py

## FILE-NAME-01 / AI-SETUP-01 — portable names and writing language

- COMPLETE: FILE-NAME-01.V1/V2 and AI-SETUP-01.V1. AI-SETUP parent remains OPEN.
- Ukrainian title transliteration uses the Resolution No. 55 letter table, NFC and contextual letters, with portable ASCII slug rules.
- Manual, duplication/import and generated batch files share bounded allocation and collision handling.
- Legacy paths, display titles, scene IDs and references remain intact; tests exercise reopen and reserved names.
- Setup captures explicit English/Ukrainian or Auto from authored prose, falling back to UI language without using template labels.
- Suggestions, outline, Auto-pilot plan and scene drafts propagate language and preserve protocol fields.
- Planning guards prevent application after changed language/settings, edited brief or obsolete review.
- Filename/core suite: 121 passed; planning/language suite: 90 passed. No live provider required.
- Full Linux offscreen suite: 1784 passed, 16 skipped in 391.59s; QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q.
- Fresh Ukrainian extraction validation and rebuilt runtime catalog passed. No project format or dependency changes.
- Review: validation and slug allocation stay in project domain, language policy separate from Qt and provider; no overwrite/migration.
- Base b7439f1. Resume AI-SETUP-02 for typed notes, structured profiles, review and atomic application.
- Resume test: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q tests/test_project_filenames.py tests/test_setup_writing_language.py tests/test_project_setup.py

## BULK-01/02 — move and assign multiple scenes

- COMPLETE: BULK-01.V1–V3 and BULK-02.V1–V3; BULK parent complete.
- Move in manuscript order to an explicitly reviewed position, using one YAML transaction; no-op writes nothing.
- Both association entry points review IDs, presence and purpose. Existing records are untouched unless presence-only updates are chosen.
- Existing guards preserve text, dirty/Undo state, links, IDs, original metadata and external edits on failure.
- Selection remains visible across a move. The operation refreshes the tree and invalidates obsolete AI results.
- Focused: 85 passed; final bulk and structured evaluation: 23 passed / 1 offscreen-native skip.
- Native Linux Qt X11/XCB: keyboard range-selection, real destination and profile assignment dialog, reopen; 1 passed.
- Full Linux run: 1741 passed / 15 skipped; one UI test retained a deleted Qt tree item across async refresh. Test now reacquires the current root and passes on rerun.
- Localization source parity and Ukrainian QM rebuild passed. No macOS or live model run in this batch.
- RAG-12.V2 bulk/late reply tests and English/Ukrainian structured companion corpus pass; dedicated single-scene integration remains open.
- Review and criterion evidence: docs/bulk-scenes.md and docs/rag-scene-links.md; no new dependencies or manifest format.
- Based on 4b920dc. Next: FILE-NAME-01, then AI-SETUP-01/02 and AI-SCENE-01, then complete RAG-12 and CHAR-DEV-01.
- Resume: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q tests/test_bulk_scenes.py tests/test_bulk_scenes_ui.py tests/test_rag_scene_links_evaluation.py

## RAG-12 — scene-linked character context (core checkpoint)

- COMPLETE: RAG-12.V1 core capture/assembly; CHECKPOINT: RAG-12 / RAG-12.V2. Parent RAG remains OPEN.
- Implemented the first six criteria; provider-payload verification is partial until the integration/evaluation gate closes.
- Scene records preserve stable IDs, names, presence, goals, purpose, development notes, state evidence and manuscript order.
- Directed relationships within each scene cast and linked profile fingerprints invalidate metadata independently of prose.
- Full target links and textual profiles are mandatory in scene-anchored retrieval. Background links are distinct and fully budgeted.
- Optional passages are omitted rather than sending truncated links; unanchored planning, spelling and translation do not add scene links.
- Exact prompt and scene-link provenance are visible in review/inline inspection; existing before/after checks reject stale metadata.
- Code owners: rag_sources, rag_context, inline_context, project analysis and Auto-writer; tests cover fake provider/UI, no real model.
- Focused Linux offscreen: 294 passed / 2 skipped; final generation/analysis follow-up assertions: 43 passed.
- Full Linux offscreen: 1722 passed / 15 skipped in 388.67s; QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q.
- CLI entrypoint stayed open under offscreen Qt. Localization: 1129 sources checked, 16 regressions passed.
- Frozen RAG-07 lexical evaluation: recall@3 1.0 per split/language; zero chronology violations; not structural evidence.
- No native macOS or live Ollama run; bulk assignment, remaining stale-reply integration and structured evaluation are still open.
- Criterion matrix and Clean Code review: docs/rag-scene-links.md. No project-format change or new dependencies.
- Main based on 8fae943. Resume RAG-12.V2 after BULK-01/02; verify association-only bulk edits, moves/deletion and late replies.
- Resume command: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q tests/test_rag_sources.py tests/test_rag_context.py tests/test_inline_retrieval_ui.py tests/test_rag_completion_ui.py

## RAG-11 — translation glossary, spelling dictionary and workflow audit

- COMPLETE: RAG-11 / RAG-11.V1 / RAG-11.V2; all five criteria and separate offline/native/live gates met.
- Selected all five RAG-11 criteria; broader RAG parent remains OPEN until RAG-12 and dependent gates close.
- Default-off translation session action: approved 256-term/16 KiB glossary across titles/scenes/character fields; ambiguity flags.
- Each full target/direction plus glossary is mandatory; exact lexical-example review, persistent exclusions/rebuild, strict single-field JSON.
- Baseline and task-read/capture checks, full unsaved targets/CRLF, cancellation, existing snapshot/final review/transaction preserved.
- Separate default-off manual spelling dictionary setting; no scene/note prose or embeddings; automatic/standalone/disabled remain target-only.
- Dictionary matches do not suppress validated findings; original Unicode offsets, underlines, explicit review and Undo retained.
- Owners: translation_context, spelling_context, translation, SpellcheckService, glossary dialog, settings and existing UI workers.
- Audit: 21 provider/bound-method references / 19 policy records, streams/retry callers inspected; infrastructure intentionally outside RAG.
- Focused final: 196 passed in 5.00s; /private/tmp/utexteditor-rag11-final-focused.log.
- Full offline: 1707 passed / 15 expected native/live skips in 380.07s; QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -xq; /private/tmp/utexteditor-rag11-full.log.
- Native V2: 7 Cocoa workflows passed in 2.89s; real keyboard/dialog controls, fake generation; /private/tmp/utexteditor-rag11-native.log.
- Live V2: 1 real hybrid inline + two-step Auto-writer smoke passed in 6.66s; /private/tmp/utexteditor-rag11-live.log.
- Live models: gemma4:12b / embeddinggemma:latest (768 dimensions), localhost:11434, requested window 26000; synthetic text, no application.
- Fresh extraction 1129 sources; UK/English validation and runtime Ukrainian headings passed; official UK QM rebuilt (1143 finished).
- Criterion matrix, completed workflow audit and seven Clean Code checklist items: docs/rag-translation-spelling.md; diff --check passed.
- Preserve unrelated staged bytecode and DS_Store; no dependencies, model installs or user configuration changes; branch main, predecessor a5722ad.
- Resume RAG-12 / RAG-12.V1: inspect association capture/assembly/provider payloads; baseline QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q tests/test_rag_sources.py tests/test_rag_context.py.

## RAG-10 — reviewed analysis and character retrieval

- COMPLETE: RAG-10 / RAG-10.V1; all four criteria met; broader RAG parent OPEN.
- Default-off scene-analysis menu toggle and separate profile checkbox; exact queued source/destination/prompt/budget review.
- Full selected scene/notes/associated profiles mandatory; contextual versus scene-only summary labels; no silent RAG truncation.
- Continuity validates only exact sent source IDs/spans; excluded/future/invented/unassociated/cross-gap citations rejected.
- Full notes and unsaved buffers retained for empty-field suggestions; selected excerpt alone can justify arc updates.
- Source/read-capture race, project/settings/profile/buffer guards; after-review worker verification before staging; Save remains separate.
- Cancelled reviews restore controls; older character requests cannot reset newer controls; no manuscript/index writes or Undo changes.
- Owners: analysis_context, analysis_retrieval, AI analysis/profile/development, character_suggestions and existing UI callers.
- New regressions: 21 domain + 32 UI cases; focused 130 passed in 2.26s before final generation-ownership guard.
- Final wider focused: 424 passed / 1 name-filter deselection in 64.64s; /private/tmp/utexteditor-rag10-final-wide.log.
- Initial full exposed an existing save-feedback test racing automatic AI; test now disables unrelated automatic spelling/completion.
- Final full: 1656 passed / 7 expected native/live skips in 369.72s; /private/tmp/utexteditor-rag10-final-full.log.
- Fresh translation extraction: 1113 sources; UK/English checks and runtime UK labels passed; UK QM rebuilt; diff --check passed.
- Native/live not run; RAG-10.V1 is offline-only; no model-quality, native accessibility or arbitrary-writer lock claims.
- Criterion matrix and all seven Clean Code review items: docs/rag-analysis-characters.md; unrelated staged bytecode/DS_Store preserved.
- Resume RAG-11 / RAG-11.V1: inspect translation.py, spellcheck_service.py, existing snapshots/review and call-site policies.
- Next baseline: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q tests/test_project_translation.py tests/test_spellcheck_service.py

## RAG-09.2–4 — reviewed planning and sequential Auto-pilot

- COMPLETE: RAG-09.2 / RAG-09.3 / RAG-09.4 / RAG-09.V1 / RAG-09; broader RAG parent OPEN; main, predecessor e10338b.
- Default-off setup checkbox adds lexical RAG to Suggest, outline and every Auto-pilot request; unchecked paths retained.
- Shared queued review shows exact destination/role/prompt/budget/source decisions; optional scene/note exclusions require rebuild.
- Brief/compact motivations mandatory; full outline title metadata and generated plan/prior drafts are not silently cut in RAG mode.
- Provisional records carry run-local IDs/full text/SHA256/status; step evidence is immutable and estimated request records capped at 16 MiB.
- New/empty projects and unavailable indexes have explicit coverage fallback; Auto-pilot refuses incomplete source snapshots.
- Baseline checked across steps and before transaction; GUI checks submitted brief/all open buffers/project/settings/request generations.
- Cancellation, late success/error, queued old callbacks and final-review changes cannot apply; old callbacks preserve new form/worker state.
- Existing additive transaction/rollback reused; no canonical index writes; successful Auto-pilot exits without an extra outline request.
- Changed: planning_context/planning_retrieval owners, AI planning/Auto-pilot, outline helper, shared review/dialog/menu callers, tests/docs/catalogs.
- Focused final: 91 passed / 1 native skip in 2.48s; /private/tmp/utexteditor-rag09-final-focused.log.
- Final full: 1603 passed / 7 expected native/live skips in 330.45s; /private/tmp/utexteditor-rag09-frozen-full.log; frozen production code.
- Translation validation passed against fresh 1107-source extraction; English intentionally partial; git diff --check passed.
- Native/live checks not run; RAG-09.V1 is offline-only; no model-quality/runtime allocation or arbitrary-writer safety claim.
- Criterion matrix and all seven Clean Code review items: docs/rag-planning-autopilot.md; unrelated bytecode/DS_Store preserved.
- Resume RAG-10 / RAG-10.V1: inspect app/ai/project_analysis.py, character workflows and their tests before selecting the next bounded batch.
- Command: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q tests/test_project_analysis.py tests/test_character_development.py

## RAG-09.1 — reviewed free-prompt project generation

- COMPLETE: RAG-09.1; RAG-09 / RAG-09.V1 and RAG parent remain OPEN; branch main, predecessor 088fd89.
- Separate AI > Generate with Project Context action; ordinary Generate remains prompt-only.
- Requires an open project and explicit token window; current scene/selection inclusion requires an explicit choice.
- Shared lexical capture, source exclusions/rebuild, exact role/prompt/destination/source/budget review; no embedding requests.
- Missing-index mandatory-only fallback is visible; author-required text is not shortened to fit.
- Streaming/non-streaming send the same captured request and full-context flags; streaming chunks remain provisional.
- Request/project/settings/editor/cursor/selection/open-buffer guards; sources verified before/after generation.
- Insert requires author review followed by another worker source check; one Qt edit block preserves Undo and disk files.
- Cancellation, stale sources/late failures, both review rejections, source exclusions and selected-text replacement covered offline.
- Changed: captured-generation/provider contract, rag_generation UI controller/menu, regression tests, README/UK and TS/QM catalogs.
- Focused final: 106 passed in 1.15s; /private/tmp/utexteditor-rag09-focused.log (new workflow/provider plus i18n).
- Full offline: 1548 passed / 7 expected skips in 298.08s; /private/tmp/utexteditor-rag09-full.log.
- Translation validation passed against fresh 1098-source extraction; English intentionally partial; git diff --check passed.
- Native/live-model checks not run; no native gate exists for RAG-09.1 and no live quality/runtime allocation claim is made.
- Criterion matrix and Clean Code completion review: docs/rag-free-prompt-generation.md; unrelated bytecode/DS_Store preserved.
- Resume RAG-09.2: read app/ai/project_planning.py, app/ui/project_brief_dialog.py and main_window project-setup callers/tests.
- Remaining RAG-09.3 Auto-pilot transient provenance and RAG-09.4 cross-workflow gate are OPEN; do not close RAG-09.V1 yet.
- Command: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q tests/test_project_setup.py

## RAG-08 — bounded automatic inline retrieval

- COMPLETE: RAG-08 / RAG-08.V1 / RAG-08.V2; RAG parent OPEN; branch main, predecessor 715fc4f.
- Separate automatic-retrieval opt-in; bound scenes only; standalone/manual paths retained; explicit token window required.
- Inputs: current paragraph, at most 1024 preceding characters, explicit cast; at most four optional earlier-scene/note passages.
- One automatic worker plus latest pending intent; existing debounce; open-buffer capture bounded before copying Qt text.
- One estimated 16 MiB memory entry keyed by scope/index/request/policy/source fingerprints/buffers/embedding identity; byte-verified hits.
- No automatic index/source-vector rebuild; cached-only hybrid uses saved vectors and query embeddings after non-modal session consent; decline uses lexical mode.
- Cooperative 1s retrieval deadline, separate 1s mandatory recapture; visible timeout/unavailable/no-hit behavior; unsafe mandatory capture skips.
- Worker source checks before/after generation, advisory watchers/1s polling, and explicit Tab verification before insertion; Esc/Undo preserved.
- Stale edits/cursor/selection/tab/project/settings/source/buffer/cancel/errors cannot apply; old auto callbacks preserve newer manual work.
- Frozen-workload final p95: retrieval cache 34.22 ms / distinct 180.49 ms (<250 ms target); fake pipeline 76.76 / 223.37 ms.
- Focused final: 234 passed / 2 native skips in 54.01s; /private/tmp/utexteditor-rag08-source-frozen-wide.log.
- Full final: 1515 passed / 7 expected skips in 278.08s; /private/tmp/utexteditor-rag08-source-frozen-full.log.
- Native Cocoa: 1 passed / 29 deselected in 0.68s; callback 1.314 ms while blocked; fake typing-to-ghost 129.451 ms incl. 100ms debounce.
- Evidence/checklist: docs/rag-inline-retrieval.md and docs/evidence/rag08; README/UK, services, UI, tests and catalogs updated.
- git diff --check passed; unrelated staged bytecode/DS_Store preserved; no live-model latency or human accessibility claims.
- Resume RAG-09 / RAG-09.V1: explicit free-prompt retrieval, planning and Auto-pilot with consent/review/stale/transaction gates.
- Command: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q

## RAG-07 — evaluated Auto-writer manuscript retrieval

- COMPLETE: RAG-07 / RAG-07.V1 / RAG-07.V2; RAG parent remains OPEN; previous commit d0e5859, branch main.
- Frozen 20-query EN/UK evaluation: all 19 predeclared gates passed; heldout recall@3 1.00/1.00 for lexical/hybrid, fixed 0/0.
- Published failures: both heldout absent queries retrieve unrelated guides; hybrid adds no recall benefit on this corpus.
- Auto-writer opt-in: per-scene exact role/prompt/source review, exclusions/rebuild, separate embedding confirmation.
- Full required notes/profiles/development and refinement scene retained; snapshots, 64 KiB reference limits and transactions unchanged.
- Earlier generated scenes become full in-memory provisional overlays only; default manuscript-order filtering and explicit presence remain.
- Exact evidence validation binds text/ranges/digests to the sent snapshot; compact review records have a 16 MiB estimated run budget.
- Source/buffer/project/settings/run checks discard stale requests/errors; cancelled author edits and Undo survive; closed dialogs released.
- Changed: auto_writer/context/evidence services, Qt options/review bridge, evaluation corpus/scripts/reports, tests and docs/catalogs.
- Focused: 127 passed / 2 native skips in 101.50s; final domain/gates 19 passed in 1.48s; final UI/locale 36 passed / 1 skip in 23.00s.
- Full offscreen: 1469 passed / 6 expected skips in 262.69s; /private/tmp/utexteditor-rag07-complete-full.log.
- Native Cocoa: 2 passed / 35 deselected in 1.71s; real options/source/rebuild/final-apply and manual RAG regression; fake providers.
- Live generation: 1 passed in 4.14s; gemma4:12b c7597fc90b86…, temporary 8192-token window, one distant source, snapshot/transaction verified.
- Evidence/limits/checklist: docs/rag-auto-writer-evaluation.md and docs/evidence/rag07; 1095 catalog entries / 1082 extracted strings validated.
- git diff --check passed; unrelated staged bytecode/DS_Store preserved; no screen-reader, general recall or arbitrary-writer safety claims.
- Resume RAG-08 / RAG-08.V1: opt-in automatic inline retrieval, bounded scheduling/consent/cache and stale-result safety; parent OPEN.
- Command: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q

## RAG-06 — embedding provider, vector cache and hybrid retrieval

- COMPLETE: RAG-06 / RAG-06.V1 / RAG-06.V2; RAG parent remains OPEN.
- Previous RAG-05 commit 1e948a1; branch main; lexical baseline recorded first on versioned EN/UK pilot.
- User approved both model downloads; compared embeddinggemma and qwen3-embedding:0.6b without changing generation settings.
- Selected embeddinggemma: 768 dimensions, digest 85462619ee72…; hybrid stays disabled by default.
- Separate embedding settings/destination consent, installed-model capability/digest checks and bounded /api/embed validation.
- Current saved vectors use an atomic scoped SQLite cache; unsaved/query vectors remain request-local.
- Bounds: 512 eligible chunks, 4096 dimensions, 8 inputs/batch, 16 MiB cache; no automatic downloads or alternate hosts.
- Cosine candidates plus deterministic RRF retain exclusions, chronology, mandatory associations, diversity and request budgets.
- Invalid/partial/failed embeddings disclose lexical fallback; cancellation/stale sources/indexes cannot publish partial cache.
- Delete Cache removes both scopes; deleted/incompatible lexical indexes cannot be resurrected by semantic requests.
- Pilot recall@3 EN/UK: lexical 0.50/0.50; selected hybrid 1.00/1.00; small selection sample, not RAG-07 held-out proof.
- Focused: 204 passed, 1 native-only skip in 52.29s; /private/tmp/utexteditor-rag06-final-focused.log.
- Full offscreen: 1443 passed, 4 skips (2 live generation + embedding + native) in 211.27s; /private/tmp/utexteditor-rag06-final-full.log.
- Explicit live embedding smoke: 1 passed in 0.94s; warm capture 73.3 ms; /private/tmp/utexteditor-rag06-final-live.log.
- Evidence/code/files/checklist: docs/rag-hybrid-retrieval.md and docs/evidence/rag06; README/UK/catalogs updated, unrelated changes preserved.
- Resume RAG-07 / RAG-07.V1: new held-out corpus and predeclared gates, then Auto-writer integration retaining full mandatory references.
- Command: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q

## RAG-05 — manual completion pilot and source review

- COMPLETE: RAG-05 / RAG-05.V1 / RAG-05.V2; RAG parent remains OPEN.
- Previous completed task: RAG-04, commit a22429d; branch main.
- Opt-in command: AI > Review RAG Completion Context; ordinary/automatic paths unchanged.
- Requires a bound project scene and explicit token window; no model allocation guessed.
- Review shows exact prompt/role, actual provider host/model, budget and source manifest.
- Source exclusions require worker recapture; mandatory scene/associated characters retained.
- Open scene/note buffers override disk without index writes; coverage limitations disclosed.
- Worker checks source stamps before dispatch and after success/failure; stale generations discard.
- Cancellation retains manuscript/undo; suggestions still require explicit Tab acceptance or Esc rejection.
- Changed: app/ui/rag_completion.py, main_window.py, app/ai/captured_completion.py, UI tests/docs/catalogs.
- Focused: 104 passed, 1 native-only skip in 45.33s; /private/tmp/utexteditor-rag05-focused.log.
- Full offscreen: 1390 passed, 3 skipped (2 live-only + 1 native) in 213.29s; /private/tmp/utexteditor-rag05-final-full.log.
- Native Cocoa: 1 passed, 24 deselected in 0.68s; macOS 27.0.1 arm64 / Qt 6.11.2; /private/tmp/utexteditor-rag05-native.log.
- Native real-dialog keyboard automation uses a fake provider; no live Ollama, other-OS or screen-reader claims.
- Catalog: 1078 finished translations; 1065 extracted strings validated; git diff --check passed.
- Clean Code checklist reviewed in docs/rag-manual-completion.md; unrelated bytecode/DS_Store preserved.
- Resume: RAG-06; first record lexical baseline and measure embedding choices before model selection; parent OPEN.
- Command: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q

## RAG-04 — retrieval and budgeted context assembly

- COMPLETE: RAG-04 / RAG-04.V1; all six acceptance criteria and the offline gate passed.
- RAG-01–03 COMPLETE; preceding commit 49db4d6; RAG parent remains OPEN.
- Changed: app/project/rag_context.py, app/ai/context_prompt.py, rag_index.py, docs/backlog/tests.
- Explicit mandatory sources, target associations and existing scene character helper are retained.
- Read-only index lookup filters source scope/fingerprints before candidate ranking.
- Changed/uncached sources and unsaved buffers use current captured passages, without index writes.
- Deterministic weighted ranking, source diversity, overlap/dedup and exact prefix shortening implemented.
- Exclusions/earlier-scene policy apply before search; later/unplaced/ambiguous context is labeled.
- Full rendered prompt, response reserve and wrappers are checked against one explicit budget.
- Returned manifest records budget, query, source decisions/fingerprints and incomplete/unavailable states.
- Source/metadata changes and cancellation reject observed stale captures; no unknown source is trusted from cache.
- Focused: 132 passed in 1.62s; log /private/tmp/utexteditor-rag04-focused.log.
- Full offscreen: 1366 passed, 2 live-only skips in 174.61s; log /private/tmp/utexteditor-rag04-final-full.log.
- Existing model/UI calls remain unchanged; integration is RAG-05 and later workflow tickets.
- Clean Code checklist reviewed: intent, ownership, safety, errors, tests, diff, report.
- Branch main; git diff --check passed; unrelated bytecode/DS_Store preserved; no native/live claims.
- Resume: RAG-05 manual completion integration; parent remains OPEN and RAG-12 cross-workflow gates pending.
- Command: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q

## RAG-03 — local lexical index

- COMPLETE: RAG-03 / RAG-03.V1; all four criteria and required offline gate passed.
- RAG-01/02 committed as aab39ee; unrelated staged bytecode/DS_Store preserved.
- Added project-ID/root-scoped SQLite FTS5 cache outside project files.
- Runtime FTS5 probe reports unavailable support without affecting existing AI/editor.
- Schema/chunk policy versions and source fingerprints drive incremental refresh.
- Private staging databases publish atomically; unchanged sources are not re-tokenized.
- Corruption/version mismatch rebuilds from source; orphan staging is never read.
- Disk-only sources persist; partial captures remove stale omitted-source passages.
- Locks/cancellation and source rechecks prevent observed obsolete publications.
- Changed: app/project/rag_index.py, app/ui/retrieval_index_dialog.py, MainWindow wiring, docs/tests/catalog.
- Focused: 392 passed in 47.52s; final targeted: 60 passed in 9.15s.
- Full offscreen: 1318 passed, 2 live-only skips in 164.65s; log /private/tmp/utexteditor-rag03-final-full.log.
- Translations validated against 1055 extracted strings; 1068 compiled translations.
- Clean Code checklist reviewed: intent, ownership, safety, errors, tests, diff, report.
- Branch main; git diff --check passed; no native/live claims or RAG-03 native gate.
- Resume: RAG-04 context retrieval/assembly; RAG parent remains OPEN; index not yet used in AI requests.
- Command: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q

## RAG-02 — source capture and chunk provenance

- COMPLETE: RAG-02 and RAG-02.V1; all four acceptance criteria verified.
- RAG-01/V1 COMPLETE; RAG parent remains OPEN.
- Added worker-only app/project/rag_sources.py; no model requests or index writes.
- Exact offsets, stable chunk IDs and semantic character-field boundaries retained.
- Disk and authoritative unsaved-buffer snapshots/chunks remain separate.
- Captures retain scene association metadata, directed relationships and order.
- Portraits excluded; incomplete coverage carries explicit source diagnostics.
- Source/byte/chunk limits bound work; cancellation aborts rather than returning partial success.
- Project path validation reused; disk/manifest/buffer rechecks reject observed changes.
- Preconditions/failure matrix: docs/rag-source-capture.md; regression: tests/test_rag_sources.py.
- Focused: 152 passed in 2.55s; log /private/tmp/utexteditor-rag02-focused.log.
- Full offscreen: 1286 passed, 2 live-only skips in 167.28s; log /private/tmp/utexteditor-rag02-full.log.
- Clean Code checklist reviewed: intent, ownership, safety, errors, tests, diff, report.
- git diff --check passed; no native/live verification claimed or required by RAG-02.
- Unrelated DS_Store/bytecode changes preserved; no commit created.
- Resume: select RAG-03 local lexical index; no blocking dependency remains.
- Command: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q

## RAG-01 — context policy and budgets

- COMPLETE: RAG-01 and RAG-01.V1; all five criteria verified.
- RAG parent remains OPEN; no retrieval/index implementation is claimed.
- Workflow matrix and source/refusal/chronology rules: docs/ai-context-policy.md.
- Added explicit token-window setting, separate from existing character limits.
- Full rendered role/prompt, output reserve and framing/safety enter one estimate.
- UTF-8 estimates are approximate; server-default mode preserves prior behavior.
- Explicit windows check architecture metadata and send num_ctx without fallback.
- Continuity refuses source starvation and limited associated-character details.
- Summary excerpts and other existing source limits remain unchanged.
- Changed: AI budget/client/analysis/provider, settings/UI, docs and regressions.
- Focused UI/AI/i18n: 471 passed; final focused selection: 120 passed, 289 deselected.
- Final full offscreen: 1248 passed, 2 skipped in 155.93s; log /private/tmp/utexteditor-rag01-final-full.log.
- Translation validation passed against 1031 extracted strings; 1044 compiled entries.
- Clean Code checklist reviewed: intent, ownership, safety, errors, tests, diff, report.
- No live Ollama/native GUI evidence claimed; neither is a RAG-01 gate.
- Unrelated bytecode/DS_Store changes preserved; no commit created.
- Resume: RAG-02 source capture/chunking; parent remains OPEN, no blockers for RAG-02.
- Command: QT_QPA_PLATFORM=offscreen PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest
