# Trellis: inherited grants not recomputed after a move

A note carries no grants of its own by default; it inherits from the notebook that contains it. Trellis stores the effective ACL in a materialised table, and a move between notebooks schedules a recompute for the moved note.

The recompute job is asynchronous. When its queue is healthy the delay is a second or two. When it is backed up, the moved note keeps the ACL of the notebook it came from, so members of the destination notebook get `403 no_grant` on it while members of the source can still read it.

Check `trellis_recompute_queue_age`. Above 60 seconds is a page.

Force a single note: `nimctl trellis acl recompute --note <note-id>`.
Force a notebook after a bulk move: `... --notebook <notebook-id>`.

If the effective ACL is still wrong after a recompute, look for an explicit per-note grant overriding inheritance.
