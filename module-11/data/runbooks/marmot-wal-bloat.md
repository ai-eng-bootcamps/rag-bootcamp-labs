# Marmot: den grows without bound (WAL not checkpointed)

The den is a single database file plus a write-ahead log. The WAL is folded back into the main file at a checkpoint, and checkpoints need a moment with no open readers. A replica that never gets one keeps appending, and the den's footprint climbs into several gigabytes although the note count is ordinary.

Known triggers: the home-screen widget on iOS holding a read transaction open, and desktop clients that are never quit.

Check `den_wal_bytes` in the diagnostics bundle. Anything over 500 MB is this problem.

Remedies:

- Fully quit and reopen the client. The cold open forces a checkpoint.
- On iOS, remove the widget, reopen the app, then add the widget again.
- If the main file is the large part instead, compaction is what is needed: Help > Optimise local data. It needs free space equal to the den's size.
