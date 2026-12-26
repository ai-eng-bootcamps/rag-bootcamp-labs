# Almanac: restore that collides with live edits

A restore sets the body of a note to an old snapshot by emitting one large op. If other replicas have unsent ops against the body as it was before the restore, Kestrel cannot merge them cleanly. The restore wins on the main note, and the other replicas' work is written out as forks.

From the collaborators' side, the text they were writing is suddenly replaced by an old state. Their work has not been destroyed; it is in the forks, which appear in the same notebook, each tagged with its origin replica.

To reduce the damage:

- Restore during a quiet period, or ask collaborators to pause.
- For a partial rollback, do not restore at all. Open the snapshot in the history panel and copy the wanted passage out.

To reverse a restore, restore the snapshot Almanac took automatically just before it. It is labelled `pre-restore`.
