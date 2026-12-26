# Quill: replicas diverge on the same note

Two clients with the same note open should converge on identical text once they have exchanged ops. Divergence means they have not: each side shows a different body and both believe they are current.

It is rare and always a bug, historically in how list re-ordering ops are transformed against concurrent inserts.

Quill detects it by itself. Every client sends a body hash with its heartbeat, and a mismatch that persists for 30 seconds raises `quill_divergence_detected`. The client then quietly reloads the note from the server state. Whatever the losing side typed in that interval is saved as a fork.

For a report:

1. Ask both parties to reload; that ends the divergence.
2. Pull the op log for the note with `nimctl quill oplog dump <note-id> --last 1h` and attach it to a bug.

Do not confuse this with ordinary relay lag, where one side is simply behind.
