# Lantern: query timeouts on very large tenants

Query nodes enforce a 2 second deadline. When it is exceeded the node returns 504 and the client displays a generic failure. For most tenants the p99 is around 80 ms; the tenants that hit the deadline have tens of millions of notes and issue leading-wildcard or one- and two-character prefix queries, which expand to enormous term sets.

Check `lantern_query_deadline_exceeded` by tenant.

Mitigations:

- Turn on `min_prefix_len=3` for the tenant. Shorter prefixes are then answered from titles only.
- Move the tenant to the large-tenant query pool, which has more memory per node: `nimctl lantern tenant set-pool <tenant> xl`.
- If one shard is far larger than the others, split it.

Do not raise the deadline. Slow queries hold a worker thread each, and a handful of them starve everybody else on the node.
