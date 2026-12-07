# Character development audit (CHAR-DEV-01)

Scope: saved scene evidence and global profile editing are independent. A
scene association is an author assertion, including mentioned-only presence.
A proposed AI arc edit is global profile text; it is not a saved scene event.

| Check | Expected contract | Initial observation / reproducer |
| --- | --- | --- |
| Manual state rows | Reopening and confirming keeps exact fields and evidence, even with pipes/newlines | The prefill joined fields with separators and the editor stripped/split them; unsafe values could change without an edit. |
| Scene order | Saved history lists each scene; projection before an earlier scene excludes target/later and unplaced facts | The previous projection always took the last event globally; it ignored previous-value conflicts. Scene prompts inserted global current state. |
| Notes and profiles | Unrelated edits preserve stored data (including multiline arc values) | The untouched profile uses captured fields, but AI arc staging regenerated all lines; multiline untouched values could become invalid when editing a different arc field. |
| Model response | Validate the schema and exact quotations in the captured excerpt | Exact substring and field validation worked; duplicate keys were accepted by the JSON parser. |
| Request/review | Author sees excerpt size and resolved language; stale forms, metadata and requests never stage values | Fields/text were read before confirmation but revision after it. Non-RAG only rechecked Qt generations, not external manifest changes. |
| Scope of accepted proposals | Selected values stage globally; only Save persists; no narrative event/evidence invented | Existing behavior deliberately keeps quotation as review evidence, not a persisted association or scene event. Preserve this behavior. |
| Chronology | Manuscript order is a review aid, not established world chronology | Ungrouped order needs explicit ambiguity. Author-entered knowledge and global background do not establish target-scene facts. |
| Stale cache / output | Meta-only updates and reassignment invalidate requests | RAG manifest fingerprints already cover these; non-RAG needs independent saved-manifest verification. |

Use the synthetic fixture in `tests/test_character_development_audit.py` together
with existing domain/UI/retrieval tests. Real model interpretation is outside
deterministic verification. Persisting AI proposal quotations or inferring
in-world chronology would change the project contract and is not part of this
audit.


## Implemented rules and evidence

- Manual association edits preserve the original goals and untouched notes/rows.
  Structured rows with embedded separators or line breaks use a lossless JSON
  representation; duplicate new rows are refused. Existing duplicate legacy
  rows are preserved when not edited. Duplicated scenes and profiles do not copy association events; deletion retains existing
  modeling semantics rather than inventing new events.
- Projection starts with a profile's initial arc state (when provided), follows
  manifest order, and does not apply a change that conflicts with a known
  previous value. The original row and evidence stay in history. Ungrouped
  global history is visibly provisional. Scene-scoped projection uses earlier
  grouped, non-excluded events with source IDs or the initial baseline. Target
  changes are a separate record; future and unplaced events are not projected.
- Anchored ordinary/RAG context uses that projection instead of the explicit
  global current arc field. Current-profile/knowledge data is still author
  guidance; source order does not prove story knowledge. Whole-project
  Auto-writer retains the separately disclosed full-cast background contract.
- Exact selected-scene quotations, validated schema/duplicates, captured
  language and excerpt limits are checked. Pending requests and accepted
  staging are verified against draft form, open scene revision, saved manifest
  and scene disk content. A proposed value stages globally; the evidence
  remains a review artifact and is not added to scene history automatically.
- Focused commands: `pytest -q tests/test_character_development_audit.py
  tests/test_character_development.py tests/test_analysis_retrieval.py
  tests/test_analysis_retrieval_ui.py tests/test_project_domain.py tests/test_rag_context.py`.
  A native Qt Linux/X11 walkthrough edited manual evidence, reviewed and
  selected one proposal, navigated to the scene, saved, reopened and canceled
  an unsaved profile edit. Native macOS and model quality were not tested.

Clean Code: stable IDs and state ownership remain in the project domain;
the UI handles form/review and workers handle filesystem assertions. Existing
scene files, YAML schema, dirty buffers and ordinary save transactions are
unchanged. New summaries are localized. Profile staging preserves untouched
multiline values and does not silently confirm disputed history.
