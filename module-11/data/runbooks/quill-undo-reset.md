# Quill: undo stack reset after a rebase

The undo stack is local to an editor session and stores inverse ops. When the client reconnects after a gap and receives remote ops for the open note, it rebases its local state. If the rebase touches blocks that undo entries refer to, those entries can no longer be applied safely, and Quill discards the stack.

From the keyboard this means Ctrl+Z does nothing, right after connectivity returns.

It is a safety trade-off, not a fault. Applying a stale inverse op could delete a collaborator's text.

What can be said to the person:

- Nothing they typed is lost. Only the ability to step backwards is.
- The history panel, backed by Almanac snapshots, is the way to get an earlier state back.
- Build 6.7 keeps undo entries for blocks the rebase did not touch, so the stack survives most reconnects.
