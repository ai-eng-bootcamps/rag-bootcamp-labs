# Trellis: revoked grant still honoured (ACL cache)

Every read path checks grants against a cache, not against the Trellis database. Entries live for ten minutes. A revocation publishes an invalidation event, and normally the cache drops the entry within a second.

If the event bus is degraded, invalidations arrive late or not at all, and a revoked principal keeps access until the entry ages out. Ten minutes is the worst case by design. Longer than that means a cache node is not expiring entries, and that is a severity-2 incident.

Verify with `nimctl trellis acl check <principal-id> <notebook-id> --bypass-cache` and compare against the same command without the flag.

Purge for one notebook: `nimctl trellis cache purge --notebook <notebook-id>`.

A replica that already downloaded the note bodies keeps them in its den until its next contact with the relay, when Kestrel tells it to drop the notebook.
