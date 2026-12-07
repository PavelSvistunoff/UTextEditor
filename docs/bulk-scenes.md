# Bulk scene movement and character assignment

The project tree uses Qt extended selection. A mixed selection is refused rather
than interpreted as a wider batch. The move review lists scene titles, IDs and
source groups, with an explicit chapter or Ungrouped destination and an end or
before-an-unselected-scene position. Scene order follows the manifest, not click
order. Selected/foreign anchors are invalid. An already-correct order is a no-op.

Either the scene selection or a character's tree action opens the assignment
review. Presence is explicitly present or mentioned; purpose defaults to empty
and applies only to new records. The unchecked default leaves existing records
intact. The explicit presence-only option does not alter any other field.
The worker reports added, unchanged and updated counts.

One manifest mutation persists each batch. Missing targets, stale reviewed
metadata, external writes and failed saves abort the entire batch. Neither
workflow writes manuscript files or touches editor undo/dirty state. Moved rows
remain selected and visible. Manifest-dependent retrieval and pending results
are invalidated, regardless of unchanged text fingerprints.

- **BULK-01.V1/V2:** offline domain + UI tests cover cross-group order, preflight,
  rollback, cancel/switch, reopening, unchanged disk text, retained selection and Undo.
- **BULK-02.V1/V2:** offline domain + UI tests cover both entry points, idempotence,
  preserved fields, external profile edits, reopened records and late AI results.
- **BULK-01.V3 / BULK-02.V3:** native Qt X11/XCB walkthrough used keyboard range
  selection, real destination review, actual list keyboard toggles and Confirm.
  Reopened manifest confirmed each operation. This is Linux native Qt-window
  evidence, not a claim about macOS, screen readers or real Ollama.
- **RAG-12:** exact-payload and late-reply tests cover metadata-only bulk changes,
  scene movement and character deletion with a stale cache. English/Ukrainian
  structured evidence is checked independently of the frozen prose scores.

Clean Code review: batch writes stay in the project domain; the dialog shows
choices without doing I/O. Failing preconditions and stale state are explicit,
not partial successes. Existing transactional persistence, stable IDs, dirty
editors and acceptance guards remain in use. No dependency or project format
changed. Added strings have a translated, rebuilt Ukrainian catalog.
