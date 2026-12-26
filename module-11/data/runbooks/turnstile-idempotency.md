# Turnstile: duplicate writes from retried requests

`POST /v2/notes` is not idempotent on its own. If the response is lost in transit and the caller retries, a second note is created. Automation platforms retry aggressively on timeouts, and that is where most reports originate.

Turnstile supports an `Idempotency-Key` request header. The first request bearing a given key is executed and its response is stored for 24 hours. Any repeat with the same key and the same body gets the stored response back, and nothing is created. The same key with a different body is answered `422 idempotency_mismatch`.

Guidance for callers: generate one key per logical operation, a UUID is fine, and reuse it across retries of that operation.

Cleaning up after the fact is the caller's job. Duplicates can be found by listing with `created_since` and grouping on title and body hash. We do not bulk-delete on a customer's behalf.
