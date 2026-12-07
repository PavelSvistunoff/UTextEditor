# Draft or regenerate a single scene

Tree actions target the selected scene ID, even when a different document tab
is active. Active-scene actions target only the bound scene tab. Blank scenes
use Generate; any nonblank authoritative editor text requires Regenerate.
Regeneration defaults to a fresh draft; including original prose is explicit.

Review shows the exact role, prompt, source IDs, model and destination before
any generation. Shared context budgeting sends the target's required cast and
directed links and explicit linked notes. Opt-in retrieval adds eligible
previous passages with their own associations, never target presence. Without
retrieval, the bounded explicit path includes at most the previous same-chapter
scene tail (1,200 characters) plus required data; it does not claim complete
manuscript coverage. An explicit context window is required for retrieval;
server-default mode uses a local conservative budget without claiming the
provider's actual window. No embeddings are sent.

Review compares full original and new prose, with Reject or Generate Again.
Retry keeps the same approved sources and rechecks them. A nonblank original
must be captured in a durable, complete revision before replacement, including
unsaved text. A worker rechecks disk and metadata; the GUI rechecks project,
settings, request and open-buffer changes before staging. An accepted draft
is one Undo command and keeps its tab dirty with autosave temporarily disabled
until explicit Save. Existing save conflict handling remains authoritative.

Evidence: exact payloads with/without original and with/without RAG, linked
notes and mention semantics, snapshot failure and stale edits, named-versus-
active target, Undo, explicit save and conflict tests. Native Linux Qt X11
walkthrough generated, regenerated, verified the snapshot, undid and saved.
No live model output claim.
