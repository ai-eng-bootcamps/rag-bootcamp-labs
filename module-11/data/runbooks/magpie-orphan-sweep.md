# Magpie: orphan sweep

A blob is committed in two steps: the bytes are uploaded, then a note op references them. If the second step never happens, because the client crashed or the op was rejected, the bytes are an orphan. The orphan sweep purges unreferenced blobs once they are 30 days old.

This matters for one situation in particular. An op that sits in a quarantined Kestrel lane does not count as a reference. If a lane stays quarantined for more than 30 days, the blobs its ops point to are swept, and releasing the lane afterwards yields notes with dangling embeds.

Before releasing any lane that was quarantined for over three weeks, protect its blobs:

`nimctl magpie orphan hold --replica <replica-id> --days 30`

To see what the next sweep will take, run `nimctl magpie orphan list --tenant <tenant> --due 7d`.
