# Almanac: gaps in snapshot history (coalescing)

Snapshots are not taken per keystroke. Almanac closes a snapshot when a note has been idle for ten minutes or after two hours of continuous editing, whichever comes first. Everything typed inside one such window is a single snapshot.

Older history is thinned as well. After 7 days only the last snapshot of each day is kept, and after 90 days the last of each week.

So a request for "the state at 14:32" often has no exact match. The nearest snapshots are the window that closed before it and the one that closed after.

There is a finer-grained source for a short while: the oplog holds individual ops for 90 days, and the storage team can replay a note to an arbitrary op with `nimctl almanac replay <note-id> --until <timestamp>`. It is slow and manual. Reserve it for cases with real stakes.
