# Turnstile: pagination cursor expired (410)

List endpoints return at most 100 items and a `next_cursor`. A cursor encodes a consistent read position and is held open on the server for ten minutes from its last use. A request with an older cursor gets `410 cursor_expired`.

Callers run into it when they do slow work between pages: fetching each note's blobs, or pausing for their own throttling, before asking for the next page.

Recommended pattern: walk all pages first and collect the ids, then do the per-item work. For a full walk that cannot finish within the limits, use `updated_since` with the timestamp of the last item processed. That needs no server-side state and can be resumed at any time.

The ten minutes are fixed, and there is nothing to tune per tenant. Do not suggest larger pages either; `limit` is clamped to 100.
