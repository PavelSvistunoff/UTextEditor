# Reviewed AI project setup

The user-facing setup wizard expects a bounded JSON proposal with an outline,
typed notes and structured character profiles. A missing note or character at
generation time is reported; the author may then clarify the brief or retry.
After a valid proposal, an editor permits title/field edits and explicit
omission of entries. Normal setup creates empty scenes. Auto-pilot drafts from
the *approved* proposal, then shows a second review before any application.

The limits are eight chapters, twelve total scenes, twelve notes, eight
profiles, 6,000 brief characters, 160 title characters, 6,000 note characters,
8 KiB per profile and 64 KiB total proposal JSON. Each drafting request is
bounded and drafts are limited to 18,000 characters. Existing character schema
validation and typed note enums apply; unknown fields, duplicate object keys,
invalid references and ambiguous duplicate names are refused. The protocol
does not offer relationships or scene assignments; it never infers presence.
New stable IDs are allocated only at application. Existing profiles/aliases
cannot be silently merged or overwritten.

Optional retrieval preserves exact prompt/destination review, isolated project
sources, bounded transient drafts, and existing selection/cancellation rules.
The additive batch uses shared filename allocation and exclusive file writes,
with one guarded manifest update and rollback cleanup. A local pre-application
revision includes captured open buffers; the worker checks current sources
before and after snapshot creation. Existing files, dirty state and Undo remain
untouched. Existing character reference notes are not migrated.

Evidence: parser/schema/rollback tests, fake-provider review and cancellation
cases, exact retrieval dispatch, and a native Qt Linux/X11 Ukrainian review
and reopen. Tests establish prompt and application behavior, not model quality.
