# Almanac: what snapshots cost against quota

Note text is free and unmetered, in the live note and in every snapshot. Snapshots of a body never count toward a principal's quota.

Blobs are another matter. A snapshot holds references to the blobs that were embedded at that moment. Removing an image from a note therefore frees nothing, because older snapshots still reference it and Magpie only purges at zero references. For P1 and T2, whose snapshots are kept indefinitely, a removed blob can stay charged for as long as the note exists.

The owner can let go of it from the history panel: "Discard attachments from history" drops blob references from all snapshots of that note. Text history is kept.

`nimctl almanac usage <principal-id>` splits the quota figure into live references and snapshot-only references, which answers most "where did my space go" tickets directly.
