# Kestrel: replica cap refusals

F0 principals may hold three live replicas. P1 and T2 have no cap. When a fourth replica tries to open a lane on F0, the relay answers `REPLICA_CAP` and the client shows its upgrade prompt.

Most tickets are not about the cap itself but about stale replicas: a reinstalled app or a browser profile that was wiped registers as a new replica, and the old record still counts.

Housekeeping rules:

- Replicas idle for 30 days are released automatically by the nightly reaper.
- The owner can release one by hand under Settings, in the list of signed-in sessions.
- From our side: `nimctl kestrel replica list --principal <id>`, then `replica release <replica-id>`.

If the count looks wrong after a release, the entitlement cache is stale; it expires in ten minutes. Do not raise the cap by hand for F0. Route requests for that to Tollbooth.
