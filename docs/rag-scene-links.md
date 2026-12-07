# RAG-12 verification: structured scene links

Scene text and scene metadata have independent fingerprints. A captured scene
links a stable scene ID and manuscript position to full association records:
stable character IDs, display names, explicit presence, purpose, goals,
development notes and recorded state changes with evidence. The textual
profile's fingerprint is part of the link; portrait bytes are not. Directed
relationships are included only when both endpoints belong to the scene's cast.
They are not reverse-inferred. Unchanged prose does not make old links current.

The scene-anchored prompt reserves the required target metadata and associated
textual profiles before retrieving any optional prose. A mentioned character is
not physically present. Earlier passages carry their own scene metadata and
never establish presence, knowledge or story state in the target. The budget
can shorten optional text but not its link metadata. A passage whose metadata
and minimum text do not fit is omitted. Anchored textual profiles omit the global current
arc value; prior-state entries carry the source scene ID (or a profile baseline)
and report unresolved previous-value conflicts. See [character development
audit](character-development-audit.md). An excluded link source cannot be
introduced by retrieving a linked scene. Unanchored requests do not acquire
scene links from the shared assembler. Auto-writer retains its existing
all-cast background; the structured target block defines the target cast.

The review and automatic inline inspection show the exact rendered prompt and
a scene-link provenance index (target/background, scene ID, chronology, IDs of
characters and relationships, metadata fingerprint). The index does not
duplicate the full records, which are visible in the prompt itself. Profile
prose and IDs in the request are data, not instructions. Metadata changes
invalidate dependent passage chunks, and existing manifest verification guards
both the send and the returned result. No project-format migration is needed.

| Criterion | Evidence / remaining work |
| --- | --- |
| Full association fields, distinct IDs and directed links | Offline capture and rendered-payload regressions include duplicate names, mention/presence, purpose, development notes and state evidence. |
| Target mandatory allocation and background metadata budget | Offline overflow, exclusion and no-hit behavior; optional passages are omitted with a reason. |
| Provenance and invalidation | Offline profile, rename, relationship, presence, add/remove, scene reorder and deletion cases; reused inline and lexical caches are checked against fresh metadata. |
| Review and actual dispatch | Fake-provider Qt worker tests cover manual and automatic inline, streamed/unstreamed scene generation, and late association-only edits. Fake-provider service tests cover analysis, character development and Auto-writer; empty-field suggestions stay unanchored. |
| Bulk and stale replies | Batch moves, assignments and character deletion invalidate stale inline captures; fresh payloads preserve target/background scope without a full lexical rebuild. |
| Structured evaluation | [Bilingual companion corpus](../benchmarks/data/retrieval-scene-links-v1.json) checks presence, direction and exact sent scene evidence through a fake provider. The frozen RAG-07 prose corpus and scores are unchanged. |
| Dedicated single-scene workflow | Fake-provider tests verify target/background links, explicit original reference, open-buffer authority, linked notes and stale-source rejection. See [single-scene drafting](scene-drafting.md). |

Clean Code review: stable IDs and explicit scope make the payload intent legible;
capture and assembly own the domain rule; the existing worker, review,
verification and Undo paths remain intact. Missing or excluded required sources
and insufficient budget fail rather than dropping fields. Focused tests cover
success and refusal; native UI and live model behavior are not inferred. No
dependencies, generated files, catalogs or broad refactors were changed.
