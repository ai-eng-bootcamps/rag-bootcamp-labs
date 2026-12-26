# Turnstile: v1 sunset

API v1 is deprecated and will be switched off on 2027-03-31. Until then every v1 response carries `Deprecation` and `Sunset` headers, and the owners of PATs that still call v1 get a monthly mail listing the endpoints they used.

What changes for a caller moving to v2:

- Base path `/v1` becomes `/v2`.
- Offset pagination is replaced by cursors.
- Note bodies are returned as Quill block JSON by default; `?format=markdown` gives the old shape back.
- Webhook payloads are wrapped in an envelope with `event_id` and `type`.

There are brownouts on the first Tuesday of each month, 14:00 to 15:00 UTC, during which v1 answers `503` with a pointer to the migration guide. They are deliberate. Do not open an incident for them.

`nimctl turnstile v1 callers --tenant <tenant>` lists the PATs and endpoints still in use.
