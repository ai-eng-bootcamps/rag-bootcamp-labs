# Almanac: tombstones and the retention sweep

Deleting a note writes a tombstone. The note leaves every list at once, but its body and snapshots are retained. The retention sweep runs nightly and purges tombstones older than 30 days, with their snapshots, and releases their blob references to Magpie.

Until the sweep, a tombstone can be lifted by the owner from the client or by us: `nimctl almanac tombstone lift <note-id>`.

After the sweep the data is gone from primary storage. Database backups are kept for 35 days, but they exist for disaster recovery and are restored only as a whole cluster. We do not extract single notes from backups, for anyone, and nobody should hint that it might be possible.

One thing is worth checking before saying no: a replica that has been offline since before the deletion still holds the body in its den. The owner can copy the text out of that client before it reconnects.
