# Marmot: den switches to read-only on low disk

When free space on the volume falls below 200 MB, Marmot mounts the den read-only to avoid a torn write. The editor still opens, but every op is rejected locally and the client shows a banner. Ops are not queued in this state; text typed after the switch stays in the editor buffer only and is gone if the app is closed.

The threshold is on free space, not on the den's own size, so this happens on machines where Nimbus itself is small.

Resolution is on the customer's side: free up space, then reopen the client. The den is remounted read-write at the next cold open, or within a minute on desktop, where we poll.

If the volume shows plenty of room and the den is still read-only, look at filesystem permissions next; a restored home directory owned by another user produces the same banner.
