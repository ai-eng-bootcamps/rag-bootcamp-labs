# Lantern: wrong analyzer for CJK and Thai text

Postings are built by a per-tenant analyzer. The default splits on whitespace and punctuation, which is useless for scripts written without spaces: a whole sentence becomes one token, and only a query for that entire sentence matches.

Tenants created before March 2025 got the default regardless of locale. Newer ones get the ICU analyzer when the signup locale is ja, zh, ko or th.

To check: `nimctl lantern tenant show <tenant>` prints the analyzer.

To fix:

1. `nimctl lantern tenant set-analyzer <tenant> icu`
2. `nimctl lantern backfill start <tenant>`

The backfill rebuilds every posting for the tenant and runs at low priority, roughly 2 million notes per hour. Queries keep working from the old postings until the swap. Individual P1 principals are tenants of one, and the same commands apply to them.
