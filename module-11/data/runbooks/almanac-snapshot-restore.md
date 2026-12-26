# Almanac: restoring a note from a snapshot

Almanac keeps a snapshot of a note's full body whenever a burst of ops ends. A restore does not rewind anything. It emits a new op that sets the body to the snapshot's content, so the restore is itself recorded and can be reversed by restoring the snapshot taken just before it.

Owners and editors can do this themselves from the note's history panel. We get involved when the panel will not load (very long histories time out) or when the request is for many notes.

Server-side:

1. `nimctl almanac snapshot list <note-id> --since 48h`
2. `nimctl almanac snapshot restore <note-id> <snapshot-id>`

Blobs referenced by the snapshot are restored along with it if Magpie still has them.

A restore travels through Kestrel like any other op. If another replica is editing the same note offline, expect a fork.
